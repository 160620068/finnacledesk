# Execution Plan: Module 4 decide_claim()

## Files to change

### 1. `claim_rules.py` - Fill in decide_claim()
**Current state:** Contains an empty function with a docstring and `raise NotImplementedError()`

**Changes:**
- Replace the NotImplementedError with the implementation
- Import `re` for vendor normalization (collapsing spaces)
- Keep the existing `from datetime import date` import
- Implement three rule checks in order: FIN-001, FIN-003, FIN-008
- Build the duplicate detection set once at the start
- Return the result dict with decision, decided_by, and checks

**Lines affected:** Approximately 10-80 (the function body only, keeping the signature and docstring)

## Tests to write

No new test files needed. The module provides `tests/test_module4.py` with 10 locked tests that cover all requirements.

## Tests to run

1. **Unit tests:** `uv run pytest tests/test_module4.py -v`
   - Expected: 10 passed

2. **Regression tests:** `uv run pytest -v`
   - Expected: All tests pass (earlier modules + Module 4)

3. **Integration test:** 
   - `uv run ask.py --receipt receipts/RC-14.png --as E012`
   - Then `uv run ask.py "Yes, file it" --as E012`
   - Expected: Reply contains "Approved automatically (AUTO-001)"

4. **Code quality:** `uv run check.py`
   - Expected: All checks PASS

## What we will NOT do

- **Not changing given files:** `claim_decision.py`, `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`, and `tests/test_module4.py` remain untouched
- **Not adding libraries:** Only using stdlib (`datetime.date` already imported, `re` for regex)
- **Not adding features:** Only implementing the three rules as specified, no extra validation or logging
- **Not creating new test files:** The 10 locked tests are sufficient (student can add extra tests in a separate file if desired, but it's not required)

## Implementation approach

The function will follow this structure:

1. **Helper function:** `_normalize_vendor(vendor: str) -> str` to lowercase, collapse spaces, and trim
2. **Build duplicate set:** Create `set()` of `(normalized_vendor, date)` tuples from `earlier_claims`
3. **Check FIN-001:** Look up grade in `rules["meal_limit"]`, compare amount ≤ limit
4. **Check FIN-003:** Parse `claim["expense_date"]` to date, calculate `(today - expense_date).days`, compare ≤ `rules["max_age_days"]`
5. **Check FIN-008:** Normalize claim's vendor, check if `(normalized_vendor, claim["expense_date"])` is in the duplicate set
6. **Determine decision:** 
   - If FIN-008 fails: `("refused", "FIN-008")`
   - Else if FIN-003 fails: `("refused", "FIN-003")`
   - Else if FIN-001 fails or grade unknown: `("manager_review", "")`
   - Else all pass: `("approved", "AUTO-001")`
7. **Return result:** Dict with decision, decided_by, and list of 3 checks

Each check dict contains: `rule_id`, `name`, `checked` (descriptive string with values), `passed` (boolean).

## Estimated effort

**One unit of work:** Implementing the single function with its helper, approximately 60-80 lines of code including comments.
