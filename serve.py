#!/usr/bin/env python3
"""QuorumGate Pareto-Verify Harness for Physical-Engineering's Last Exam (PLE).

Combines `custom-openai` (`base_engine.py`: full MCPClient support, SSE streaming with
Gemini thought signatures & Claude cache_control/signed-thinking preservation, context
compaction, and deadline-safe retries) with `plan-verify`'s fresh-context adversarial
verification and a Pareto-optimal `reasoning_effort` schedule:

  1. Short/Smoke Fast-Path: Tasks with short prompts or tight smoke budgets run in a
     single pass so `kit check` (`smoke`, `mcp`, `--cancel-test`) finishes rapidly.
  2. Planner (`PLAN_EFFORT=medium`, read-only tools + MCP discovery, <=10% clock):
     Inspects project files and extracts a verbatim `[HARD CONSTRAINTS G=1]` ledger,
     exact deliverable file paths/formats, and unit/equation check criteria.
  3. Worker (`DISCOVERY_EFFORT=low` on initial discovery turns -> `SYNTH_EFFORT=high`
     on engineering calculation & synthesis turns; 22% clock reserved for verification):
     Stores the `[HARD CONSTRAINTS G=1]` ledger inside `messages[1]` so `compact()`
     (`self.messages[:2] + [notes] + ...`) NEVER drops any hard constraint!
  4. Fresh-Context Hard-Constraint Verifier (`VERIFY_EFFORT=high`, clean conversation,
     `bash` + `read_file` + MCP inspection, up to `MAX_FIX_ROUNDS=2`):
     Independently recomputes governing equations, SI units, and hard safety/feasibility
     constraints (`s = 0.4*p + 0.6*G*O'`) using Python/SymPy/SciPy in the container,
     failing closed (`gaps` -> Worker repair) if any hard constraint or file format fails.
"""
from __future__ import annotations

import os
import sys
from typing import Any

import base_engine as be
import taskbridge

MAX_EFFORT_MODELS = be.MAX_EFFORT_MODELS


def _cap_effort(requested: str) -> str:
    """Clamp `max` -> `high` on models (like Gemini) that reject `max` with HTTP 400."""
    req = requested.strip().lower()
    if req == "max" and not any(m in be.MODEL.lower() for m in MAX_EFFORT_MODELS):
        return "high"
    return req


PLAN_EFFORT = _cap_effort(os.environ.get("PLAN_EFFORT", "medium"))
DISCOVERY_EFFORT = _cap_effort(os.environ.get("DISCOVERY_EFFORT", "low"))
SYNTH_EFFORT = _cap_effort(os.environ.get("SYNTH_EFFORT", be.EFFORT))
VERIFY_EFFORT = _cap_effort(os.environ.get("VERIFY_EFFORT", be.EFFORT))
DISCOVERY_TURNS = int(os.environ.get("DISCOVERY_TURNS", "3"))
MAX_FIX_ROUNDS = int(os.environ.get("MAX_FIX_ROUNDS", "2"))

PLAN_SHARE = 0.10
VERIFY_SHARE = 0.22
MIN_PHASE_SEC = 120.0

PLANNER_SYSTEM = """You are the Lead Principal Engineer planning a physical-engineering deliverable in a Linux container ({workdir}) with no internet access.{mcp}

Inspect the workspace files using read-only commands (`ls`, `read_file`, MCP inspection) — DO NOT create or modify any project deliverable files yet.
Reply with a concise, structured Engineering Execution & Verification Ledger containing:
1. `[DELIVERABLE PATHS & FORMATS]`: Every required output path, schema, sheet/section name, and binary/office format.
2. `[HARD CONSTRAINTS G=1]`: Every safety factor, code limit, dimensional/capacity bound, clash/clearance rule, and feasibility constraint (violating even ONE hard constraint sets G=0 and caps score at 0.4!).
3. `[COMPUTATION & UNIT PLAN]`: Exact governing equations, SI/imperial unit conversions, and how to verify them with Python (`sympy`, `scipy`, `numpy`)."""

VERIFIER_SYSTEM = """You are an independent Principal Engineering Peer Reviewer auditing deliverables in a Linux container ({workdir}).{mcp}

You have a clean context containing ONLY the original task, the `[HARD CONSTRAINTS G=1]` ledger, and the Worker's summary.
Rules:
1. Open and inspect EVERY declared deliverable file (and MCP state if applicable). Do NOT modify deliverable files yourself.
2. Run independent Python (`python3 -c ...` with `numpy`/`scipy`/`sympy` if installed in container) checks via `bash` to re-verify:
   - 100% of hard safety & feasibility constraints (`G=1`),
   - Unit conversions (kN vs N, MPa vs Pa, mm vs m, kVA vs W, etc.),
   - File existence, non-empty valid formatting (xlsx/docx/pdf/json/csv/dxf), and completeness of every requested item.
3. Fail-closed gate: ONLY if 100% of deliverables exist in the exact requested format AND every hard constraint holds with zero numerical/unit discrepancies, reply with the single word:
PASS
Otherwise, reply with a numbered list of concrete, actionable defects (exact file path, constraint violated, expected vs actual number/unit)."""


READ_ONLY_BUILTIN_NAMES = {"bash", "read_file"}


class ParetoRoleAgent(be.Agent):
    """Role-specialized subclass of `custom-openai`'s streaming + MCP `Agent`."""

    def __init__(
        self,
        session: taskbridge.Session,
        *,
        role: str,
        initial_effort: str,
        adaptive_worker: bool = False,
        read_only: bool = False,
    ) -> None:
        super().__init__(session)
        self.role = role
        self.adaptive_worker = adaptive_worker
        self.turn_index = 0
        if read_only:
            self.tools = [t for t in be.TOOLS if t["function"]["name"] in READ_ONLY_BUILTIN_NAMES]
        self._set_effort(initial_effort)

    def _set_effort(self, level: str) -> None:
        # Only update if endpoint hasn't stripped `self.effort` as unsupported
        if self.effort or self.turn_index == 0:
            self.effort = {"reasoning_effort": _cap_effort(level)}

    async def complete(self, head: str = "") -> Any:
        self.turn_index += 1
        if self.adaptive_worker and self.effort:
            target_eff = DISCOVERY_EFFORT if self.turn_index <= DISCOVERY_TURNS else SYNTH_EFFORT
            self.effort = {"reasoning_effort": target_eff}
        return await super().complete(head=head)

    async def run_phase(
        self,
        *,
        system_template: str,
        user_prompt: str,
        stop_when_left_sec: float,
        record_final: bool,
        existing_messages: list[dict[str, Any]] | None = None,
    ) -> str:
        mcp_desc = await self.connect_mcp()
        left = self.session.time_left()
        self.finish_margin = max(be.FINISH_MARGIN_SEC, stop_when_left_sec)
        if left is not None and stop_when_left_sec == 0:
            self.finish_margin = min(be.FINISH_MARGIN_SEC, max(left, 0) / 4)

        if existing_messages is None:
            self.messages = [
                {
                    "role": "system",
                    "content": system_template.format(
                        workdir=self.session.workdir,
                        mcp=mcp_desc,
                        minutes=int(left / 60) if left else "unlimited",
                    ),
                },
                {"role": "user", "content": user_prompt},
            ]
        else:
            self.messages = existing_messages

        nudges, head = 0, ""
        while True:
            left = self.session.time_left()
            if left is not None and left < self.finish_margin:
                ans = await self.finish(f"Phase {self.role} time budget reached.")
                if record_final and ans:
                    self.session.final_message = ans
                return ans
            try:
                reply = await self.complete(head=head)
            except be.OutOfTime:
                ans = await self.finish("Time budget reached while waiting on model.")
                if record_final and ans:
                    self.session.final_message = ans
                return ans
            except be.CutOff:
                ans = await self.finish("Step deadline reached.")
                if record_final and ans:
                    self.session.final_message = ans
                return ans

            arguments = [be.parse_arguments(call) for call in reply.calls.values()]
            if reply.text or reply.calls:
                self.messages.append(reply.message())
            text = be.visible(head + reply.text)
            if record_final and text:
                self.session.final_message = text

            if not reply.calls:
                if be.visible(reply.text) and reply.finish == "length":
                    nudges, head = 0, head + reply.text
                    self.messages.append(
                        {
                            "role": "user",
                            "content": (
                                f"Your reply was cut off at the {self.max_output}-token limit. "
                                "Continue where it stopped; write large deliverables to files."
                            ),
                        }
                    )
                    continue
                if be.visible(reply.text) or nudges >= 2:
                    return text or (self.session.final_message if record_final else "")
                nudges += 1
                self.messages.append(
                    {"role": "user", "content": "Continue and conclude with your structured response."}
                )
                continue

            nudges, head = 0, ""
            for call, args in zip(reply.calls.values(), arguments):
                result = (
                    await self.run_tool(call["name"], args)
                    if isinstance(args, dict)
                    else args
                )
                if reply.finish == "length" and isinstance(args, str):
                    result += (
                        f" Your reply hit the {self.max_output}-token limit; write large files in chunks."
                    )
                self.messages.append({"role": "tool", "tool_call_id": call["id"], "content": result})
            left = self.session.time_left()
            if left is not None:
                rem_phase = max(0, int((left - self.finish_margin) // 60))
                self.messages[-1]["content"] += f"\n[{rem_phase} minutes left in {self.role} phase]"
            if self.prompt_tokens > self.compact_at():
                await self.compact()


def _is_short_smoke_task(session: taskbridge.Session) -> bool:
    total = session.time_left()
    if total is not None and total < 540:
        return True
    if len(session.instruction.strip()) < 280:
        return True
    return False


async def solve(session: taskbridge.Session) -> str:
    print(
        f"[quorumgate-pareto-verify] workdir={session.workdir} model={be.MODEL} mcp={len(session.mcp_servers)}",
        file=sys.stderr,
    )
    # Fast-path for `kit check` smoke/MCP probes and short tasks
    if _is_short_smoke_task(session):
        fast = ParetoRoleAgent(
            session,
            role="fast_worker",
            initial_effort=SYNTH_EFFORT,
            adaptive_worker=False,
            read_only=False,
        )
        return await fast.run()

    total = session.time_left()
    plan_stop = 0.0 if total is None else total * (1.0 - PLAN_SHARE)
    work_stop = 0.0 if total is None else total * VERIFY_SHARE

    # 1. Planner (`medium` effort)
    planner = ParetoRoleAgent(
        session,
        role="planner",
        initial_effort=PLAN_EFFORT,
        adaptive_worker=False,
        read_only=True,
    )
    ledger = await planner.run_phase(
        system_template=PLANNER_SYSTEM,
        user_prompt=session.instruction,
        stop_when_left_sec=plan_stop,
        record_final=False,
    )
    await session.log(f"[planner ledger]\n{ledger[:1200]}")

    # 2. Worker (`low` discovery turns -> `high` synthesis turns)
    # Placing `ledger` inside `messages[1]` guarantees `compact()` (`messages[:2] + ...`) NEVER drops hard constraints!
    worker_prompt = (
        f"{session.instruction}\n\n"
        "---\n"
        "## MANDATORY EXECUTION & HARD-CONSTRAINT LEDGER (PRESERVED VERBATIM)\n"
        f"{ledger}\n"
        "---\n"
        "Execute all calculations via code (`python3`), verify units and every `[HARD CONSTRAINTS G=1]` item, "
        "write all deliverables at their exact requested paths/formats, and re-open each deliverable to confirm."
    )
    worker = ParetoRoleAgent(
        session,
        role="worker",
        initial_effort=DISCOVERY_EFFORT,
        adaptive_worker=True,
        read_only=False,
    )
    summary = await worker.run_phase(
        system_template=be.SYSTEM,
        user_prompt=worker_prompt,
        stop_when_left_sec=work_stop,
        record_final=True,
    )

    # 3. Fresh-Context Hard-Constraint Verifier (`G=1` Fail-Closed Audit, up to `MAX_FIX_ROUNDS`)
    for fix_round in range(1, MAX_FIX_ROUNDS + 1):
        left = session.time_left()
        ver_stop = 0.0 if total is None else max(be.FINISH_MARGIN_SEC, total * (VERIFY_SHARE / 2.5))
        if left is not None and (left - ver_stop) < MIN_PHASE_SEC:
            break

        verifier = ParetoRoleAgent(
            session,
            role=f"verifier_r{fix_round}",
            initial_effort=VERIFY_EFFORT,
            adaptive_worker=False,
            read_only=True,
        )
        ver_prompt = (
            f"## Original Task\n{session.instruction}\n\n"
            f"## Hard-Constraint & Deliverable Ledger\n{ledger}\n\n"
            f"## Worker Deliverable Summary\n{summary}"
        )
        verdict = await verifier.run_phase(
            system_template=VERIFIER_SYSTEM,
            user_prompt=ver_prompt,
            stop_when_left_sec=ver_stop,
            record_final=False,
        )
        await session.log(f"[verifier round {fix_round}] {verdict[:1200]}")

        cleaned = verdict.strip("*_` \r\n\t").upper()
        if cleaned == "PASS":
            break

        left_after = session.time_left()
        if left_after is not None and (left_after - be.FINISH_MARGIN_SEC) < MIN_PHASE_SEC:
            break

        # Repair round in Worker's conversation with high synthesis effort
        worker.adaptive_worker = False
        worker._set_effort(SYNTH_EFFORT)
        worker.messages.append(
            {
                "role": "user",
                "content": (
                    "An independent Principal Reviewer audited your deliverables and found these concrete "
                    f"hard-constraint / deliverable defects (Round {fix_round}):\n\n{verdict}\n\n"
                    "Fix EVERY defect directly in the deliverable files, re-verify numerically with code, "
                    "and reply with your updated deliverable summary."
                ),
            }
        )
        summary = (
            await worker.run_phase(
                system_template=be.SYSTEM,
                user_prompt=worker_prompt,
                stop_when_left_sec=float(be.FINISH_MARGIN_SEC),
                record_final=True,
                existing_messages=worker.messages,
            )
            or summary
        )

    return summary or session.final_message


if __name__ == "__main__":
    taskbridge.run(solve)
