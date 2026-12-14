# QuorumGate Pareto-Verify Harness (`quorumgate-pareto-verify`)

Entry repository for **Google — Agent Harness on Physical-Engineering's Last Exam (PLE)**.

## Architecture
1. **Full MCP + Container Tooling (`base_engine.py`):** Supports `bash`, `read_file`, `write_file`, `edit_file`, and task-local MCP servers (`mcp_find`, `mcp_call`, `<server>__<tool>` for CAD, spreadsheets, documents, and email) with SSE streaming, Gemini thought-signature preservation, and Claude prompt-cache markers.
2. **Adaptive `reasoning_effort` Pareto Schedule (`serve.py`):**
   - **Planner (`medium`):** Extracts a structured `[HARD CONSTRAINTS G=1]`, `[DELIVERABLE PATHS & FORMATS]`, and `[COMPUTATION & UNIT PLAN]` ledger.
   - **Worker (`low` discovery -> `high` synthesis):** Preserves the `[HARD CONSTRAINTS G=1]` ledger inside `messages[1]` so context compaction never drops any safety/feasibility constraint.
   - **Fresh-Context Adversarial Verifier (`high`):** Audits every deliverable file in a clean context, independently recomputing SI units and hard constraints (`s = 0.4p + 0.6 G O'`) with Python (`sympy`/`scipy`/`numpy`) before returning `PASS` (or driving up to 2 targeted repair rounds).

## Local Validation (`google-research/ple`)
```bash
uv run --directory ../ple_repo python -m kit check /home/nvidia/dev/challenge/ple_pareto_harness
```
