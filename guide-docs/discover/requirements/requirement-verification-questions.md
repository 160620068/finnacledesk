# Requirements Verification Questions - Module 3a

## Question 1: Empty input model - which Pydantic pattern?

The tool must accept no inputs. Which pattern should we use?

A. An empty Pydantic model: `class GetMyClaimsInput(BaseModel): pass`
B. No Pydantic model at all; just check in the function body
C. A model with `model_config = {"extra": "forbid"}` and no fields
D. Other (please describe)

**Recommended:** A

**Why:** Following the existing `SearchHandbookInput` pattern. An empty BaseModel is the standard way to declare "no inputs allowed" in a type-safe manner, and it integrates naturally with FastMCP's validation.

[Answer]:


## Question 2: Error message when asker_id is missing

What should the error message say when there's no asker_id in the request?

A. "Missing asker_id in request metadata"
B. "Authentication required"
C. "No asker_id provided. This tool can only be called with an authenticated user."
D. Other (please describe)

**Recommended:** A

**Why:** Direct and specific. The test checks that "asker" appears in the message (lowercase), so this passes and clearly explains what's wrong.

[Answer]:


## Question 3: Date sorting - which field to use?

The spec says "newest first". Which date field should we sort by?

A. `expense_date` (when the expense happened)
B. `submitted_on` (when the claim was filed)
C. Either one, they're close enough
D. Other (please describe)

**Recommended:** B

**Why:** "Newest first" in a claims context typically means the most recently submitted claim. The test expects `["EXP-0031", "EXP-0027"]` for E012. Looking at the data: EXP-0031 submitted 2026-12-02, EXP-0027 submitted 2026-11-21. This confirms sorting by `submitted_on` descending.

[Answer]:


## Question 4: Logging approach

Where should we log and what level?

A. `logger.info()` for each call, like `search_handbook` does
B. `logger.debug()` to keep it quieter
C. No logging at all
D. Other (please describe)

**Recommended:** A

**Why:** Consistency with the existing `search_handbook` tool. Logging who called the tool is important for security audit trails in a finance system.

[Answer]:


## Question 5: Return format for unknown employee

What should the tool return when the asker_id doesn't match any employee or has no claims?

A. An empty list `[]`
B. An error message
C. `None`
D. Other (please describe)

**Recommended:** A

**Why:** The test `test_an_unknown_employee_gets_no_claims` expects `claims_for("E999") == []`. An employee with no claims is a valid state, not an error.

[Answer]:


## Assumptions

1. **CSV reading:** We'll read `data/expense_claims.csv` using Python's standard `csv` module, similar to how other data files are likely accessed.

2. **Field names match exactly:** The CSV column names (`claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `submitted_on`) will be returned as-is in the JSON.

3. **Amount is numeric:** The `amount` field in the CSV will be converted to a number (int or float) in the JSON output, not kept as a string.

4. **No decided_by in output:** The CSV has a `decided_by` field, but the test only checks for 8 fields. We'll include all CSV fields in the output for completeness.

5. **File paths:** The tool will look for the CSV at `data/expense_claims.csv` relative to the project root (where the MCP server runs with `cwd=PROJECT_FOLDER`).

6. **Error handling:** If the CSV file is missing or unreadable, we'll let the exception propagate (the tool will fail), since this is a configuration/deployment error.
