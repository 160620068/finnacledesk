# Module 5: Requirement Verification Questions

## Question 1: Token format validation strictness

When checking a token's form in `check_token()`, how strict should the claim ID pattern be?

**Options:**
- A. Accept any claim ID format (just check it's not empty) ✓ **Recommended**
- B. Validate it matches the EXP-\d+ pattern exactly
- C. Check it starts with EXP- but allow any characters after
- D. Other (please describe)

**Reasoning:** The test file shows tokens like "EXP-0035" but doesn't test strict validation of the claim ID format. The docstring says "claim IDs look like EXP-0035" (descriptive) rather than "must be". Being lenient here means the function works if the ID format ever changes slightly, and approvals.py already validates that the claim exists.

**[Answer]:**

---

## Question 2: Expired token information

When a token is expired, should `check_token()` still return the parsed claim_id and decision?

**Options:**
- A. Yes, return the parsed claim_id and decision even when expired ✓ **Recommended**
- B. No, return empty strings like we do for invalid tokens
- C. Return claim_id but not decision
- D. Other (please describe)

**Reasoning:** The test `test_an_expired_link_is_refused()` expects `("expired", "EXP-0035", "reject")`, so it wants the parsed values even though the token is expired. This makes sense: the manager can see which claim the expired link was for.

**[Answer]:**

---

## Question 3: Token parsing error handling

If a token has the right number of parts but the expiry isn't a valid integer, what should happen?

**Options:**
- A. Return ("invalid", "", "") immediately ✓ **Recommended**
- B. Let the exception propagate
- C. Try to parse it as a float first, then reject if that fails
- D. Other (please describe)

**Reasoning:** The docstring says "the expiry is digits" and the test `test_a_badly_formed_token_is_refused()` expects invalid for malformed tokens. Catching the ValueError and returning invalid is the safest approach.

**[Answer]:**

---

## Question 4: Signature comparison edge case

If the parsed signature from the token is not exactly 64 hex characters, should we still use `hmac.compare_digest()`?

**Options:**
- A. Check length first, return invalid without calling compare_digest if wrong length ✓ **Recommended**
- B. Call compare_digest even if lengths differ
- C. Pad the shorter one to 64 characters before comparing
- D. Other (please describe)

**Reasoning:** `hmac.compare_digest()` protects against timing attacks when comparing two valid signatures. If the format is wrong (not 64 hex chars), it's clearly invalid and there's no security benefit to constant-time comparison. Checking the format first makes the code clearer.

**[Answer]:**

---

## Question 5: Database transaction isolation in record_decision()

The function doesn't commit, but should it set any transaction isolation level?

**Options:**
- A. No, let approvals.py control the transaction entirely ✓ **Recommended**
- B. Yes, set BEGIN IMMEDIATE inside the function
- C. Yes, set SERIALIZABLE
- D. Other (please describe)

**Reasoning:** The rule says "record_decision() doesn't commit; approvals.py runs it inside its own transaction." Looking at approvals.py's decide() function, it already does `BEGIN IMMEDIATE` before calling record_decision(). We shouldn't interfere with that.

**[Answer]:**

---

## Question 6: Row count check in record_decision()

After the UPDATE statement, how should we determine if this was the first click?

**Options:**
- A. Check if cursor.rowcount equals 1 ✓ **Recommended**
- B. Query the database again to verify the status changed
- C. Check if rowcount is greater than 0
- D. Other (please describe)

**Reasoning:** The UPDATE has WHERE clause filtering on claim_id (unique primary key) and status. It can only change 0 rows (already decided) or 1 row (this is the first click). Checking rowcount == 1 directly answers "was this the first click?"

**[Answer]:**

---

## Assumptions

1. **HMAC encoding:** The payload for HMAC will be encoded as UTF-8 bytes before signing, and the result will be lowercase hexadecimal (Python's hmac.hexdigest() default behavior).

2. **Token parts delimiter:** The token parts are always joined and split using a single dot character ('.').

3. **Decision values:** The decision field will only be "approve" or "reject" - no other values are valid.

4. **Database schema:** The claims table has columns `claim_id` (primary key), `status`, and `decided_by` as used in the test file.

5. **Empty string convention:** When check_token() returns invalid, it returns empty strings for claim_id and decision as shown in the test expectations.

6. **No logging:** The functions in links.py should not log anything - approvals.py handles all logging.

Please review these questions and assumptions. Mark your answers in the [Answer]: lines.
