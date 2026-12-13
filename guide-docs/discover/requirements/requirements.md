# Requirements: decide_claim() for Module 4

## Goal
Implement `decide_claim()` in `claim_rules.py` to decide whether an expense claim is approved automatically, refused, or sent to a manager's review. The decision is made in pure Python code that cannot be manipulated by text on a receipt, unlike an AI model.

## Functional requirements

### FR-1: Apply three rules in order
Check FIN-001 (meal limit by grade), FIN-003 (30-day deadline), and FIN-008 (duplicate detection) in that order. All three checks are recorded in the result with their rule_id, name, what was checked, and pass/fail status.

**Test:** `test_a_claim_that_passes_all_three_rules_is_approved` expects all three checks present and passed.

### FR-2: FIN-001 meal limit by grade
Compare the claim amount against the meal limit for the employee's grade from `rules["meal_limit"]`. Pass if amount ≤ limit. If the grade has no known limit or the grade is empty, the claim goes to manager_review (not approved, not refused).

**Test:** `test_exactly_at_the_meal_limit_passes` (₹2500 for grade 3 passes), `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval` (₹2501 fails), `test_the_limit_depends_on_the_grade` (different limits for grades 1 and 2), `test_no_known_limit_for_the_grade_goes_to_the_manager` (empty grade → manager_review).

### FR-3: FIN-003 thirty-day deadline
Calculate claim age as `(today - expense_date).days`. Pass if age ≤ `rules["max_age_days"]` (30). Refuse with decided_by "FIN-003" if the claim is 31 days old or older.

**Test:** `test_thirty_days_old_passes` (exactly 30 days passes), `test_thirty_one_days_old_is_refused_by_fin_003` (31 days → refused, FIN-003).

### FR-4: FIN-008 duplicate detection
Build a set of (normalized_vendor, date) pairs from `earlier_claims` once at the start. Normalize vendors by converting to lowercase, collapsing runs of spaces to one space, and trimming. Refuse with decided_by "FIN-008" if the claim's (normalized vendor, date) is in the set.

**Test:** `test_a_duplicate_is_refused_by_fin_008` ("Cafe  Aroma " on 2026-12-07 matches earlier "CAFE AROMA" on same date), `test_same_vendor_on_another_day_is_not_a_duplicate` (different dates are not duplicates).

### FR-5: Refusal priority
If a claim fails multiple rules, duplicate (FIN-008) takes priority over deadline (FIN-003). Both are recorded in checks, but decided_by reports the highest priority refusal.

**Test:** `test_a_duplicate_wins_over_the_deadline` (a claim that is both duplicate and late is refused with FIN-008).

### FR-6: Decision outcomes
Return one of three decisions:
- **"approved"** with decided_by "AUTO-001" only when all three rules pass.
- **"refused"** with decided_by "FIN-008" (duplicate) or "FIN-003" (late), following the priority in FR-5.
- **"manager_review"** with decided_by "" for anything not clearly approved or refused (over the meal limit, unknown grade, etc.).

**Test:** All test assertions check decision and decided_by pairs.

### FR-7: Check detail
Each check includes rule_id, name, checked (a string describing what was compared, with values formatted for readability), and passed (boolean).

**Test:** `test_each_check_says_what_was_compared` asserts each check has non-empty "checked" and a boolean "passed".

## Guardrails

### GR-1: Pure function, no I/O
`decide_claim()` performs no AI calls, no file access, no database queries, and does not read the system clock. All inputs arrive as arguments. This makes it impossible for text on a receipt to influence the decision logic, and makes the function trivially testable.

**Enforcement:** The function signature accepts only four arguments (claim dict, rules dict, earlier_claims list, today date). Code review will confirm no use of external libraries for I/O, no imports beyond datetime.date.

**Test:** The test file runs with no API keys, no database connection, and no files open. `test_a_claim_that_passes_all_three_rules_is_approved` and all others pass in isolation.

### GR-2: Date comparison as dates, not text
Compare dates using `datetime.date` objects, not string comparison, to avoid bugs from text sorting ("2026-11-09" vs "2026-12-09").

**Enforcement:** Parse claim["expense_date"] using `date.fromisoformat()`. Subtract dates to get a timedelta, then use `.days` for the integer day count.

**Test:** `test_thirty_days_old_passes` and `test_thirty_one_days_old_is_refused_by_fin_003` rely on correct date arithmetic.

### GR-3: Safe defaults for edge cases
If the claim has an unexpected grade, missing vendor, or other anomaly, default to "manager_review" rather than crash or approve incorrectly.

**Enforcement:** Use `.get()` with defaults when accessing the rules dictionary. Check that vendors are non-empty strings before normalizing.

**Test:** `test_no_known_limit_for_the_grade_goes_to_the_manager` checks empty grade handling.

## How requirements are tested

- **Unit tests:** `tests/test_module4.py` has 10 locked tests covering all three rules, edge cases (at the limit, at the deadline), priorities, and check structure. All must pass.
- **Integration test:** `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` ends with "Approved automatically (AUTO-001)", confirming decide_claim integrates correctly with the full receipt flow.
- **Regression:** `uv run pytest` passes all earlier module tests, confirming no breakage.
- **Code quality:** `uv run check.py` passes (ruff linter and formatter).
