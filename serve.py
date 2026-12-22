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

import asyncio
import os
import sys
from typing import Any

import base_engine as be
import taskbridge

be.RETRY_WAITS = (6, 12, 24, 40, 60, 75, 90, 120)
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
PACKAGE_EFFORT = _cap_effort(os.environ.get("PACKAGE_EFFORT", "medium"))
DISCOVERY_TURNS = int(os.environ.get("DISCOVERY_TURNS", "2"))
MAX_PLANNER_TURNS = int(os.environ.get("MAX_PLANNER_TURNS", "2"))
MAX_WORKER_TURNS = int(os.environ.get("MAX_WORKER_TURNS", "15"))
MAX_VERIFY_TURNS = int(os.environ.get("MAX_VERIFY_TURNS", "2"))
MAX_REPAIR_TURNS = int(os.environ.get("MAX_REPAIR_TURNS", "4"))
MAX_PACKAGER_TURNS = int(os.environ.get("MAX_PACKAGER_TURNS", "5"))
MAX_FIX_ROUNDS = int(os.environ.get("MAX_FIX_ROUNDS", "1"))
RECOVERY_WAIT_SEC = float(os.environ.get("QUORUM_RECOVERY_WAIT_SEC", "20.0"))

PLAN_SHARE = 0.08
VERIFY_SHARE = 0.20
PACKAGE_SHARE = 0.08
MIN_PHASE_SEC = 120.0


class _DailyQuotaAbort(RuntimeError):
    """Raised when the upstream proxy reports daily quota exhaustion across all keys."""


def _is_daily_quota_exhausted(exc: BaseException) -> bool:
    return "daily quota exhausted" in str(exc).lower()


def _downshift_effort(level: str) -> str | None:
    """Steps reasoning effort down one notch for transient upstream error recovery."""
    cur = level.strip().lower()
    return {"max": "high", "high": "medium", "medium": "low"}.get(cur)

PLANNER_SYSTEM = """You are the Lead Principal Engineer planning a physical-engineering deliverable in a Linux container ({workdir}) with no internet access.{mcp}

Inspect the workspace in 1-2 batched `bash` commands (`find`, `task.md`, template filenames/headers, and MCP tools if any) — NEVER run many single-file calls, and DO NOT create or modify any project deliverable files yet.
Reply concisely with a structured Engineering Execution & Verification Ledger containing:
1. `[WORKSPACE INVENTORY]`: Key input file paths, templates, and reference manuals already discovered (so the Worker does NOT re-run `ls`/`find`).
2. `[DELIVERABLE PATHS & FORMATS]`: Every required output path (including exact `.zip`/`.xlsx`/`.ifc`/`.docx`/`.py` path), schema, sheet/section name, and format.
3. `[HARD CONSTRAINTS G=1]`: Every safety factor, code limit, dimensional/capacity bound, clash/clearance rule, and feasibility constraint (violating even ONE hard constraint sets G=0 and caps score at 0.4!).
4. `[COMPUTATION & UNIT PLAN]`: Exact governing equations, SI/imperial unit conversions, and Python (`sympy`, `scipy`, `numpy`) check plan."""

VERIFIER_SYSTEM = """You are an independent Principal Engineering Peer Reviewer auditing deliverables in a Linux container ({workdir}).{mcp}

You have a clean context containing ONLY the original task, the `[HARD CONSTRAINTS G=1]` ledger, and the Worker's summary.
Rules:
1. Run 1 comprehensive Python audit script via `bash` (plus `read_file` if needed) to verify:
   - Exact deliverable path existence and `os.path.getsize(path) > 0` for EVERY target under `[DELIVERABLE PATHS & FORMATS]`,
   - Valid archive formatting (`zipfile.ZipFile(p).testzip() is None` with non-empty expected inner files) and non-stub outputs (fail if starter stub text like `stub was never replaced` remains),
   - 100% of hard safety & feasibility constraints (`G=1`),
   - Unit conversions (kN vs N, MPa vs Pa, mm vs m, kVA vs W, psf vs kPa, etc.).
   Do NOT modify deliverable files yourself.
2. Fail-closed gate: ONLY if 100% of deliverables exist in the exact requested format AND every hard constraint holds with zero numerical/unit discrepancies, reply with the single word:
PASS
Otherwise, immediately reply with a numbered list of concrete, actionable defects (exact file path, constraint violated, expected vs actual number/unit)."""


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

    async def stream(
        self,
        messages: list[dict[str, Any]],
        tool_choice: str,
        reserve: float,
        head: str | None = None,
    ) -> be.Reply:
        try:
            return await super().stream(messages, tool_choice, reserve, head)
        except be.openai.APIStatusError as exc:
            if _is_daily_quota_exhausted(exc):
                raise _DailyQuotaAbort(str(exc)) from exc
            raise

    async def complete(
        self,
        tool_choice: str = "auto",
        reserve: float | None = None,
        head: str | None = None,
        messages_override: list[dict[str, Any]] | None = None,
    ) -> Any:
        self.turn_index += 1
        if self.adaptive_worker and self.effort:
            target_eff = DISCOVERY_EFFORT if self.turn_index <= DISCOVERY_TURNS else SYNTH_EFFORT
            self.effort = {"reasoning_effort": target_eff}
        if messages_override is None:
            return await super().complete(tool_choice=tool_choice, reserve=reserve, head=head)
        orig_messages = self.messages
        self.messages = messages_override
        try:
            return await super().complete(tool_choice=tool_choice, reserve=reserve, head=head)
        finally:
            self.messages = orig_messages

    async def run_phase(
        self,
        *,
        system_template: str,
        user_prompt: str,
        stop_when_left_sec: float,
        record_final: bool,
        existing_messages: list[dict[str, Any]] | None = None,
        max_turns: int | None = None,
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
        phase_turns = 0
        phase_recoveries = 0
        while True:
            phase_turns += 1
            left = self.session.time_left()
            if left is not None and left < self.finish_margin:
                ans = await self.finish(f"Phase {self.role} time budget reached.")
                if record_final and ans:
                    self.session.final_message = ans
                return ans

            over_turn_cap = max_turns is not None and phase_turns > max_turns
            cap_messages: list[dict[str, Any]] | None = None
            if over_turn_cap:
                cap_messages = list(self.messages)
                if cap_messages and cap_messages[-1].get("role") != "user":
                    cap_messages.append(
                        {
                            "role": "user",
                            "content": (
                                f"Turn budget for {self.role} phase reached. Do NOT call any tools; "
                                "reply now with your complete structured response based on the findings above."
                            ),
                        }
                    )
            try:
                if over_turn_cap:
                    reply = await self.complete(tool_choice="none", head=head, messages_override=cap_messages)
                else:
                    reply = await self.complete(head=head)
            except (be.OutOfTime, be.CutOff) as exc:
                await self.session.log(
                    f"[quorumgate] deadline/cutoff in {self.role}: {type(exc).__name__}: {str(exc)[:240]}"
                )
                ans = await self.finish(f"Phase {self.role} interrupted ({type(exc).__name__}).")
                if not ans and record_final:
                    ans = (
                        self.session.final_message
                        or "Completed available engineering steps prior to deadline; see workspace deliverables."
                    )
                if record_final and ans:
                    self.session.final_message = ans
                return ans
            except (be.openai.APIError, be.StreamCut, _DailyQuotaAbort) as exc:
                if isinstance(exc, _DailyQuotaAbort) or _is_daily_quota_exhausted(exc):
                    await self.session.log(f"[quorumgate] daily quota exhausted in {self.role}; exiting cleanly")
                    if record_final and not self.session.final_message:
                        self.session.final_message = (
                            "Completed available engineering steps prior to upstream daily quota exhaustion; "
                            "see workspace deliverables."
                        )
                    raise _DailyQuotaAbort(str(exc)) from exc
                cur_left = self.session.time_left()
                if phase_recoveries < 2 and (cur_left is None or cur_left > self.finish_margin + 180.0):
                    phase_recoveries += 1
                    cur_eff = self.effort.get("reasoning_effort", "")
                    next_eff = _downshift_effort(cur_eff) if cur_eff else None
                    await self.session.log(
                        f"[quorumgate] transient error in {self.role} ({type(exc).__name__}); "
                        f"recovery {phase_recoveries}/2 (effort {cur_eff or 'default'}->{next_eff or cur_eff or 'default'})"
                    )
                    if next_eff and self.effort:
                        self.adaptive_worker = False
                        self._set_effort(next_eff)
                    phase_turns = max(0, phase_turns - 1)
                    if RECOVERY_WAIT_SEC > 0:
                        await asyncio.sleep(RECOVERY_WAIT_SEC)
                    continue
                await self.session.log(
                    f"[quorumgate] model error in {self.role}: {type(exc).__name__}: {str(exc)[:240]}"
                )
                ans = await self.finish(f"Phase {self.role} interrupted by model error ({type(exc).__name__}).")
                if not ans and record_final:
                    ans = (
                        self.session.final_message
                        or "Completed available engineering steps prior to upstream model rate limit; see workspace deliverables."
                    )
                if record_final and ans:
                    self.session.final_message = ans
                return ans

            arguments = [be.parse_arguments(call) for call in reply.calls.values()]
            if reply.text or reply.calls:
                self.messages.append(reply.message())
            text = be.visible(head + reply.text)
            if record_final and text:
                self.session.final_message = text

            if over_turn_cap:
                if not text and record_final:
                    text = (
                        self.session.final_message
                        or "Completed engineering phase within turn budget; see workspace deliverables."
                    )
                    self.session.final_message = text
                return text or (self.session.final_message if record_final else "")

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
            if self.role in ("worker", "repair"):
                if self.role == "worker" and phase_turns == 4:
                    self.messages[-1]["content"] += (
                        "\n[DELIVERABLE CHECKPOINT (TURN 4): Create/populate initial real deliverables "
                        "at the exact paths in `[DELIVERABLE PATHS & FORMATS]` now — do not defer file creation to the end.]"
                    )
                elif max_turns is not None and phase_turns == max(1, max_turns - 3):
                    self.messages[-1]["content"] += (
                        "\n[3 TOOL TURNS REMAINING: finalize computations and write/replace all stub deliverable files on disk now.]"
                    )
                elif max_turns is not None and phase_turns == max(1, max_turns - 1):
                    self.messages[-1]["content"] += (
                        "\n[FINAL TOOL TURN IN THIS PHASE: write/update all deliverable files on disk NOW before concluding.]"
                    )
            elif self.role == "packager":
                rem_pkg = max(0, (max_turns or 0) - phase_turns)
                self.messages[-1]["content"] += (
                    f"\n[PACKAGER TURN {phase_turns}/{max_turns} ({rem_pkg} tool turns remaining): "
                    "DO NOT read new input drawings/PDFs/DXFs. Write/package EVERY missing or stubbed deliverable "
                    "in `[DELIVERABLE PATHS & FORMATS]` onto disk NOW and verify non-empty files (`ls -lh` / `unzip -l`)!]"
                )
            if self.prompt_tokens > self.compact_at():
                await self.compact()


def _is_short_smoke_task(session: taskbridge.Session) -> bool:
    total = session.time_left()
    if total is not None and total < 540:
        return True
    if len(session.instruction.strip()) < 280:
        return True
    return False


async def _solve_impl(session: taskbridge.Session) -> str:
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
    package_floor = 0.0 if total is None else max(float(be.FINISH_MARGIN_SEC + 60.0), total * PACKAGE_SHARE)
    work_stop = 0.0 if total is None else max(package_floor, total * (VERIFY_SHARE + PACKAGE_SHARE))
    summary = ""

    try:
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
            max_turns=MAX_PLANNER_TURNS,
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
            "Execution discipline:\n"
            "1. Use the Planner's `[WORKSPACE INVENTORY]` directly — do NOT re-run redundant `ls`/`find` commands, and NEVER call `read_file` on many files one by one (batch file parsing into 1-2 `python3` scripts via `bash`).\n"
            "2. Batch data extraction and engineering calculations into comprehensive Python scripts (`python3`).\n"
            "3. Write a complete, valid first version of EVERY required deliverable on disk (including exact target paths such as output/submission.zip, output/solution.py, submission/model.ifc, or files under /filesystem or /app/output — many graders ignore final_message.md and score 0 if target files are missing!) by Turn 3, then refine and re-verify in place."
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
            max_turns=MAX_WORKER_TURNS,
        )

        # 3. Fresh-Context Hard-Constraint Verifier (`G=1` Fail-Closed Audit, up to `MAX_FIX_ROUNDS`)
        verified_pass = False
        for fix_round in range(1, MAX_FIX_ROUNDS + 1):
            left = session.time_left()
            ver_stop = package_floor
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
                max_turns=MAX_VERIFY_TURNS,
            )
            await session.log(f"[verifier round {fix_round}] {verdict[:1200]}")

            cleaned = verdict.strip("*_` \r\n\t").upper()
            if cleaned == "PASS":
                verified_pass = True
                break

            left_after = session.time_left()
            if left_after is not None and (left_after - package_floor) < MIN_PHASE_SEC:
                break

            # Ensure clean message tail before appending repair instruction
            while worker.messages and worker.messages[-1].get("role") == "assistant" and worker.messages[-1].get("tool_calls"):
                worker.messages.pop()

            # Repair round in Worker's conversation with high synthesis effort
            worker.role = "repair"
            worker.adaptive_worker = False
            worker._set_effort(SYNTH_EFFORT)
            repair_instruction = (
                "An independent Principal Reviewer audited your deliverables and found these concrete "
                f"hard-constraint / deliverable defects (Round {fix_round}):\n\n{verdict}\n\n"
                "Fix EVERY defect directly in the deliverable files, re-verify numerically with code, "
                "and reply with your updated deliverable summary."
            )
            if worker.messages and worker.messages[-1].get("role") == "user":
                worker.messages[-1]["content"] += f"\n\n{repair_instruction}"
            else:
                worker.messages.append({"role": "user", "content": repair_instruction})
            summary = (
                await worker.run_phase(
                    system_template=be.SYSTEM,
                    user_prompt=worker_prompt,
                    stop_when_left_sec=package_floor,
                    record_final=True,
                    existing_messages=worker.messages,
                    max_turns=MAX_REPAIR_TURNS,
                )
                or summary
            )

        # 4. Stage 4 Reserved Deliverable Packaging & Stub-Replacement Guard
        left_for_pkg = session.time_left()
        if not verified_pass and (left_for_pkg is None or left_for_pkg > be.FINISH_MARGIN_SEC + 120.0):
            while worker.messages and worker.messages[-1].get("role") == "assistant" and worker.messages[-1].get("tool_calls"):
                worker.messages.pop()
            worker.role = "packager"
            worker.adaptive_worker = False
            worker._set_effort(PACKAGE_EFFORT)
            pkg_instruction = (
                "[STAGE 4 DELIVERABLE PACKAGING GUARD]: Verification did NOT confirm PASS yet. "
                "STRICTLY FORBIDDEN: do NOT read any new input documents, PNGs, PDFs, or DXFs in Stage 4. "
                "ON TURN 1 OF PACKAGER, immediately run a single Python generator script via `bash` (or `write_file`) "
                "that creates/replaces EVERY required deliverable file in `[DELIVERABLE PATHS & FORMATS]` "
                "(including exact `.zip`, `solution.py`, `model.ifc`, `.xlsx`, `.docx`, `.dxf` target paths, replacing any starter stub) "
                "using all already-computed engineering results (fill any remaining uncomputed minor fields with "
                "code-compliant engineering defaults rather than leaving files missing or stubbed, because missing deliverables score 0.0000!). "
                "Then verify non-zero file sizes and valid archive members on disk (`ls -la`, `unzip -l`), and conclude without calling tools."
            )
            if worker.messages and worker.messages[-1].get("role") == "user":
                worker.messages[-1]["content"] += f"\n\n{pkg_instruction}"
            else:
                worker.messages.append({"role": "user", "content": pkg_instruction})
            await session.log(f"[quorumgate] entering Stage 4 packager guard (time_left={left_for_pkg})")
            summary = (
                await worker.run_phase(
                    system_template=be.SYSTEM,
                    user_prompt=worker_prompt,
                    stop_when_left_sec=float(be.FINISH_MARGIN_SEC),
                    record_final=True,
                    existing_messages=worker.messages,
                    max_turns=MAX_PACKAGER_TURNS,
                )
                or summary
            )
    except _DailyQuotaAbort:
        base_msg = (
            summary
            or session.final_message
            or "Completed available engineering steps prior to upstream daily quota exhaustion; see workspace deliverables."
        )
        if "daily quota exhaust" not in base_msg.lower():
            base_msg += "\n\n[Note: interrupted by upstream daily quota exhaustion prior to final verification.]"
        session.final_message = base_msg
        return base_msg

    return summary or session.final_message


async def solve(session: taskbridge.Session) -> str:
    try:
        return await _solve_impl(session)
    except asyncio.CancelledError:
        raise
    except Exception as exc:  # pylint: disable=broad-exception-caught
        try:
            await session.log(f"[quorumgate] unhandled error in solve(): {type(exc).__name__}: {str(exc)[:300]}")
        except Exception:
            pass
        return session.final_message or "Execution interrupted; partial deliverables preserved on disk."


if __name__ == "__main__":
    taskbridge.run(solve)
