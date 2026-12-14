# Code Generation Plan: decide_claim()

## Step 1: Add import for regex
- [x] Add `import re` at the top of `claim_rules.py` (after the existing `from datetime import date`)

## Step 2: Create vendor normalization helper
- [x] Write `_normalize_vendor(vendor: str) -> str` function above `decide_claim()`
- [x] Implementation: lowercase the vendor, use `re.sub(r'\s+', ' ', ...)` to collapse spaces, then `.strip()` to trim edges
- [x] Add docstring explaining the normalization (lowercase, collapse spaces, trim)

## Step 3: Build the duplicate detection set
- [x] At the start of `decide_claim()`, create an empty set
- [x] Loop through `earlier_claims` and add `(_normalize_vendor(claim["vendor"]), claim["expense_date"])` tuples to the set
- [x] This set is used once in Step 7 for O(1) lookup

## Step 4: Initialize the checks list
- [x] Create empty list `checks = []` to collect the three check dicts

## Step 5: Implement FIN-001 meal limit check
- [x] Extract `grade = claim.get("grade", "")` and `amount = float(claim["amount"])`
- [x] Look up `limit = rules["meal_limit"].get(grade)` (returns None if grade not found)
- [x] If limit is None: `passed = False`, checked message indicates "no limit known for grade X"
- [x] If limit is not None: `passed = (amount <= limit)`, checked message shows "₹X against limit ₹Y for grade Z"
- [x] Append check dict to `checks` with rule_id "FIN-001", name "Meal limit for grade", checked string, and passed boolean

## Step 6: Implement FIN-003 deadline check
- [x] Parse `expense_date = date.fromisoformat(claim["expense_date"])`
- [x] Calculate `age_days = (today - expense_date).days`
- [x] Extract `max_age = rules["max_age_days"]`
- [x] `passed = (age_days <= max_age)`
- [x] Checked message shows "X days old against limit of Y days"
- [x] Append check dict with rule_id "FIN-003", name "Submitted within deadline", checked string, passed boolean

## Step 7: Implement FIN-008 duplicate check
- [x] Normalize the claim's vendor: `normalized = _normalize_vendor(claim["vendor"])`
- [x] Create tuple `claim_key = (normalized, claim["expense_date"])`
- [x] `passed = (claim_key not in duplicate_set)` from Step 3
- [x] If passed: checked message "No earlier claim with same vendor and date"
- [x] If not passed: checked message "Duplicate of earlier claim: vendor X on date Y"
- [x] Append check dict with rule_id "FIN-008", name "No duplicate claim", checked string, passed boolean

## Step 8: Determine the decision
- [x] Check if FIN-008 failed: if `checks[2]["passed"] == False`, decision is `("refused", "FIN-008")`
- [x] Else check if FIN-003 failed: if `checks[1]["passed"] == False`, decision is `("refused", "FIN-003")`
- [x] Else check if FIN-001 failed or grade was unknown: if `checks[0]["passed"] == False`, decision is `("manager_review", "")`
- [x] Else all three passed: decision is `("approved", "AUTO-001")`

## Step 9: Return the result dict
- [x] Return dict with three keys:
  - `"decision"`: one of "approved", "refused", "manager_review"
  - `"decided_by"`: "AUTO-001", "FIN-003", "FIN-008", or "" as determined in Step 8
  - `"checks"`: the list of three check dicts built in steps 5-7

## Step 10: Verify implementation
- [x] Remove the `raise NotImplementedError()` line
- [x] Ensure no blank lines or formatting issues
- [x] Check that the function signature and docstring remain unchanged

---

**Implementation notes:**

- **Why this order matters:** We check all three rules and record them, but the decision logic (Step 8) respects the priority: duplicate > deadline > meal limit failure.
- **Why normalize once:** Building the set in Step 3 means each duplicate check in Step 7 is O(1), not O(n).
- **Why date.fromisoformat:** The claim's expense_date is a string "YYYY-MM-DD"; we convert it to a date object so we can subtract dates and get `.days`.
- **Why .get() with no default for meal_limit:** If the grade isn't in the dict, `.get()` returns None, which we detect and mark as "not passed" with manager_review.
