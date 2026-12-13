# Execution Plan: Module 3a - Expense Claims Tool

## Files to Change

### 1. `finnacle_mcp_server/server.py`
**What:** Add the `get_my_expense_claims` tool after the existing `search_handbook` tool.

**Changes:**
- Add an empty Pydantic input model `GetMyClaimsInput(BaseModel)` with no fields
- Add the `@mcp.tool()` decorated function `get_my_expense_claims`
- Read `asker_id` from context using `asker_id_from(ctx)`
- Raise error if `asker_id` is None
- Read `data/expense_claims.csv` using Python's `csv.DictReader`
- Filter claims where `employee_id == asker_id`
- Sort by `expense_date` descending (newest first)
- Convert `amount` to numeric (float)
- Return as JSON array

**Why only this file:** The tool is an MCP server capability. The runtime (`mcp_runtime.py`) already knows how to call MCP tools and pass `asker_id` in metadata. The tests are locked. No other files need changes.

## Tests to Write

No new test files needed. The locked test file `tests/test_module3a.py` already has 7 comprehensive tests:
1. Tool exists in MCP server
2. Employee sees only their own claims
3. Claims ordered newest first
4. All expected fields present
5. Tool takes no inputs
6. No asker is refused
7. Unknown employee gets empty list

These tests cover all functional requirements and guardrails.

## Tests to Run

1. **Unit tests:** `uv run pytest tests/test_module3a.py` - all 7 tests must pass
2. **Integration test 1:** `uv run tools_check.py --as E017` - should show only EXP-0033
3. **Integration test 2:** `uv run tools_check.py --as E012` - should show EXP-0031 and EXP-0027 in that order
4. **System check:** `uv run check.py` - all existing checks must still pass

## What We Will NOT Do

- Change `mcp_runtime.py` (already handles metadata correctly)
- Change `tests/test_module3a.py` (locked)
- Change `handler.py` or agent code (Module 3b's scope)
- Add chat page UI (Module 3b's scope)
- Read `data/employees.csv` (not needed; claims CSV has employee_id)
- Add caching or performance optimization
- Add extra filtering parameters (date range, status, etc.)
- Create additional test files (the locked tests are sufficient)

## Effort Estimate

**One unit of work:** Add one tool function to one file, following the existing `search_handbook` pattern. Expected completion time: 15-20 minutes including test runs.
