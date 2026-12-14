# Requirement verification questions for Module 4

## Question 1: Check order and refusal priority
When a claim fails multiple rules (for example it is both a duplicate and past the deadline), which refusal wins?

**A)** FIN-008 duplicate always wins, regardless of other failures (recommended)  
**B)** FIN-003 deadline wins if it fails, otherwise FIN-008  
**C)** The first check that fails wins  
**D)** Both are recorded as refused  
**E)** Other (please describe)

**Why I recommend A:** Test `test_a_duplicate_wins_over_the_deadline` explicitly checks that a duplicate that is also late is refused with decided_by "FIN-008". This tells us FIN-008 has priority over FIN-003.

[Answer]:

## Question 2: Exact vendor matching normalization
When comparing vendors for duplicates, how much normalization should we apply?

**A)** Lower case only, preserve all spacing (recommended)  
**B)** Lower case and collapse all runs of spaces to one space  
**C)** Lower case, collapse spaces, and trim leading/trailing spaces  
**D)** Lower case, remove all spaces entirely  
**E)** Other (please describe)

**Why I recommend C:** The test shows "Cafe  Aroma " (with extra spaces inside and trailing) matching "CAFE AROMA" (no extra spaces). The rule says "ignoring capitals and extra spaces", which means normalize case, collapse multiple spaces to one, and trim edges. This is the most practical interpretation that makes the test pass.

[Answer]:

## Question 3: Edge case - claim exactly at the deadline
A claim that is exactly 30 days old: does it pass or fail FIN-003?

**A)** Pass (30 days is within the limit) (recommended)  
**B)** Fail (must be less than 30 days)  
**C)** Other (please describe)

**Why I recommend A:** The test `test_thirty_days_old_passes` with expense_date "2026-11-09" and today "2026-12-09" (exactly 30 days) expects "approved". The docstring says "at most max_age_days old passes (30 days passes, 31 fails)".

[Answer]:

## Question 4: Unknown or missing grade
When a claim has an empty grade or a grade not in the rules' meal_limit dictionary, what should decide_claim return?

**A)** manager_review with decided_by "" (recommended)  
**B)** refused with decided_by "FIN-001"  
**C)** approved if the other rules pass  
**D)** Other (please describe)

**Why I recommend A:** Test `test_no_known_limit_for_the_grade_goes_to_the_manager` expects decision "manager_review" for grade="". The docstring says "anything not clearly fine (over the limit, or no limit known for the grade) goes to manager review, never to approval".

[Answer]:

## Question 5: Check structure detail level
How detailed should the "checked" field be in each check?

**A)** Show the actual values compared, e.g. "₹2600 against limit ₹2500 for grade 3" (recommended)  
**B)** Show only the rule name  
**C)** Show the values without formatting, e.g. "2600 against 2500"  
**D)** Other (please describe)

**Why I recommend A:** Test `test_each_check_says_what_was_compared` asserts that each check has a non-empty "checked" field. The claim_decision.py code shows how the desk's checks format values (e.g., using _rupees() for amounts). We should provide similar detail so a person reviewing the decision can see exactly what was compared.

[Answer]:

## Question 6: Date comparison implementation
For the deadline check, should we calculate the age in days using simple date arithmetic?

**A)** Yes, use (today - expense_date).days and compare to max_age_days (recommended)  
**B)** Convert both to timestamps  
**C)** Use a date utility library  
**D)** Other (please describe)

**Why I recommend A:** Python's datetime.date supports subtraction returning a timedelta, and timedelta.days gives the integer number of days. This is the simplest, most readable approach for "30 days old" logic, and matches the natural language in the rules.

[Answer]:

---

## Assumptions

1. **decide_claim is pure and synchronous:** It receives all needed data as arguments (claim dict, rules dict, earlier_claims list, today date) and returns a result dict immediately. No I/O, no AI calls, no database or file access.

2. **The three rules are always checked in order:** FIN-001 (meal limit), then FIN-003 (deadline), then FIN-008 (duplicate). All three checks are recorded in the result even if an earlier one fails.

3. **Refusals stop at the first refusal reason:** If FIN-003 fails, the decision is "refused" with decided_by "FIN-003", even if we haven't checked FIN-008 yet. But if FIN-008 also fails, it takes priority (see Question 1).

4. **"approved" only when all three pass:** A claim is "approved" with decided_by "AUTO-001" only if all three rules pass. If any rule fails but the failure is not an outright refusal (e.g., over the meal limit), the decision is "manager_review".

5. **Case-insensitive vendor matching with space normalization:** For duplicate detection, vendors are normalized to lowercase with collapsed and trimmed spaces before comparison (see Question 2).

6. **Empty or missing values trigger manager_review:** If the claim has missing or invalid values (e.g., empty vendor, invalid date format), decide_claim should handle it gracefully by sending to manager_review rather than crashing, though the tests don't explicitly cover this.
