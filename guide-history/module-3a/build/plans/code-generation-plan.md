# Code Generation Plan: Module 3a - Expense Claims Tool

## File: finnacle_mcp_server/server.py

Working on one file only. Each step adds code after the existing `search_handbook` tool, following its pattern.

### Step 1: Add the empty input model
- [x] Add `GetMyClaimsInput(BaseModel)` class with no fields
- [x] Add docstring: "The checked input of get_my_expense_claims."
- [x] Place it after `SearchHandbookInput` model

**Why:** Pydantic validates that the tool receives no arguments. An empty model is the type-safe way to declare "no inputs allowed."

### Step 2: Add the tool function signature and decorator
- [x] Add `@mcp.tool()` decorator
- [x] Define `get_my_expense_claims(ctx: Context) -> str:`
- [x] Note: No input parameters besides `ctx`, because the model provides no arguments

**Why:** FastMCP requires the `@mcp.tool()` decorator. The function signature has only `ctx` (the Context) since we have no other inputs.

### Step 3: Write the tool's docstring for the AI model
- [x] Write multi-line docstring describing what the tool returns
- [x] List all 8 fields: claim_id, employee_id, expense_date (YYYY-MM-DD), vendor, category, amount (rupees), status, decided_by, submitted_on (YYYY-MM-DD)
- [x] State that it takes no input
- [x] State that claims are newest first (by expense_date)

**Why:** The AI model reads this docstring to understand when to call the tool and what it returns. Clear field descriptions prevent the model from misinterpreting the data.

### Step 4: Check for authenticated asker
- [x] Get `asker_id` using `asker_id = asker_id_from(ctx)`
- [x] Check `if asker_id is None:`
- [x] Raise `ValueError("Authentication required: Missing asker_id in request metadata")`

**Why:** Security guardrail GR2. We must reject unauthenticated calls immediately, before reading any data.

### Step 5: Log the tool call
- [x] Add `logger.info("get_my_expense_claims called by %s", asker_id)`

**Why:** Audit trail for a finance system. Matches the pattern in `search_handbook`.

### Step 6: Read and filter the claims CSV
- [x] Import `csv` at top of file
- [x] Open `data/expense_claims.csv` with `open()` and `csv.DictReader`
- [x] Filter rows where `row["employee_id"] == asker_id`
- [x] Collect matching rows into a list
- [x] Close the file (use `with` statement for automatic closing)

**Why:** DictReader gives us each row as a dictionary with column names as keys. Filtering by exact employee_id match enforces guardrail GR1.

### Step 7: Convert and sort the claims
- [x] Convert each `row["amount"]` from string to float
- [x] Keep all other fields as-is (strings)
- [x] Sort the list by `expense_date` descending using `sorted(claims, key=lambda c: c["expense_date"], reverse=True)`

**Why:** The CSV stores amounts as text; we need numbers. Sorting newest first meets FR1. Python's string comparison works for ISO dates (YYYY-MM-DD).

### Step 8: Return JSON
- [x] Use `json.dumps(claims, ensure_ascii=False)` and return the string
- [x] Import `json` at top (already imported for search_handbook)

**Why:** MCP tools return strings. We use JSON to structure the data. `ensure_ascii=False` preserves any Unicode characters in vendor names.

### Step 9: Verify no print statements
- [x] Review the entire function for any `print()` calls
- [x] Confirm only `logger.info()` is used for output

**Why:** Guardrail GR3. Printing to stdout breaks the MCP server's JSON-RPC protocol.

## Checklist Cross-Reference

After completing all steps, the code will satisfy:
- **Code generation plan checklist:**
  - Asker read with `getattr(ctx.request_context.meta, "asker_id", None)` ✓ (using helper function that does this)
  - Pydantic model accepts no fields ✓ (Step 1)
  - Tool description states fields, formats, no input ✓ (Step 3)
  - Logs to stderr only ✓ (Steps 5 and 9)
  - `mcp` version stays 1.30.0 ✓ (no dependency changes)

## Implementation Notes

- The existing `asker_id_from(ctx)` helper already uses `getattr(ctx.request_context.meta, "asker_id", None)`, so we'll call that helper
- The CSV path `data/expense_claims.csv` is relative to the project root where the MCP server runs (set by `cwd=PROJECT_FOLDER` in mcp_runtime.py)
- We don't need to validate CSV structure; if the file is malformed, let the exception propagate (deployment/config error)
