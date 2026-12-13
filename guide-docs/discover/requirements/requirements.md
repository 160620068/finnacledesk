# Requirements: Module 3a - Expense Claims Tool

## Goal
Add a secure MCP tool `get_my_expense_claims` that returns an employee's own expense claims. The tool enforces data privacy: an employee can only see their own claims, never another employee's data.

## Functional Requirements

### FR1: Tool returns employee's own claims
The tool reads expense claims from `data/expense_claims.csv` and returns only those where `employee_id` matches the authenticated asker. Claims are sorted by `expense_date` descending (newest expense first) and returned as a JSON array.

**Test:** `test_an_employee_sees_only_their_own_claims` and `test_claims_come_newest_first` verify that E017 sees only EXP-0033, and E012 sees [EXP-0031, EXP-0027] in that order.

### FR2: Tool accepts no input parameters
The tool is declared with an empty Pydantic input model, giving the AI model no way to specify which employee's data to retrieve. The model can only call the tool with no arguments.

**Test:** `test_the_tool_takes_no_inputs` checks that the tool's `inputSchema` has no properties.

### FR3: Asker identity comes from system metadata
The tool reads `asker_id` from `ctx.request_context.meta` using `getattr(ctx.request_context.meta, "asker_id", None)`. This metadata is set by `mcp_runtime.py`, never by the AI model.

**Test:** All tests use `call_tool(session, TOOL, {}, asker_id)` which puts `asker_id` in `_meta`, not in arguments.

### FR4: Each claim has complete data
Each returned claim includes all CSV fields: `claim_id`, `employee_id`, `expense_date` (as YYYY-MM-DD string), `vendor`, `category`, `amount` (as numeric rupees), `status`, `decided_by`, and `submitted_on` (as YYYY-MM-DD string).

**Test:** `test_each_claim_has_the_described_fields` verifies all 8 fields are present and dates are formatted correctly.

### FR5: Unknown employees get empty results
If `asker_id` doesn't match any employee in the claims data, the tool returns an empty list (not an error). This handles both non-existent employees and employees with no claims.

**Test:** `test_an_unknown_employee_gets_no_claims` verifies `claims_for("E999") == []`.

## Guardrails (Security Requirements)

### GR1: No cross-employee data access
The tool filters claims by exact match on `employee_id == asker_id`. There is no parameter the model can control to request another employee's data. The filtering happens in the tool's implementation, not in the caller.

**Enforcement:** The tool's input model has no fields. The asker_id comes from `ctx.request_context.meta`, which the model cannot write.

**Test:** `test_an_employee_sees_only_their_own_claims` and `test_claims_come_newest_first` verify only the asker's claims are returned.

### GR2: Unauthenticated calls are rejected
If `asker_id` is `None` or missing from the request metadata, the tool raises an error immediately: "Authentication required: Missing asker_id in request metadata". The tool never returns any data without a valid asker.

**Enforcement:** Check `asker_id is None` at the start of the function and raise an error before reading the CSV.

**Test:** `test_a_call_with_no_asker_is_refused` verifies the error is raised and the message contains "asker".

### GR3: MCP protocol integrity
The tool logs to `stderr` only (using `logger.info()`), never to `stdout`. Printing to stdout breaks the MCP server's JSON-RPC communication with the desk.

**Enforcement:** Use `logger = logging.getLogger(__name__)` and call `logger.info()` only. No `print()` statements.

**Test:** Manual verification during `tools_check.py` runs - the tool must not break the MCP connection.

## Testing Approach

**Unit tests:** `pytest tests/test_module3a.py` runs 7 tests that verify functionality and security through the real MCP server.

**Integration tests:** `uv run tools_check.py --as E017` and `--as E012` call the tool through MCP as the desk will, and display the actual JSON output.

**System check:** `uv run check.py` verifies the entire desk still works (all modules pass).

## Out of Scope
- Agent logic to decide when to call this tool (Module 3b)
- UI to display claims in the chat page (Module 3b)
- Caching or performance optimization
- Additional filtering (by date range, status, etc.)
