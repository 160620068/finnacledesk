# Module 5: Requirements - Signed Links and "First Click Wins"

## Goal

Implement four functions in `links.py` that enable secure manager approval decisions through signed links. Each link carries an HMAC-SHA256 signature that prevents forgery, and the database ensures only the first click (approve or reject) is recorded, even if multiple clicks arrive simultaneously.

## Functional Requirements

### FR1: Generate HMAC-SHA256 signatures
`sign(payload, key)` creates a 64-character lowercase hexadecimal HMAC-SHA256 signature of the payload (UTF-8 encoded) using the provided key.

**Test:** `test_the_signature_is_hmac_sha256_in_hex()` verifies the signature matches the expected hash, differs for different payloads or keys, and contains only hex characters.

### FR2: Create signed tokens
`make_token(claim_id, decision, expires_at, key)` builds a token in the format `claim_id.decision.expires_at.signature` where the signature covers the first three parts joined by dots.

**Test:** `test_a_good_link_works()` confirms the token has the correct format with three dots and passes validation.

### FR3: Validate token integrity and freshness
`check_token(token, key, now)` returns `(outcome, claim_id, decision)` where outcome is "ok", "invalid", or "expired". It validates:
- Format: claim_id matches `EXP-\d+`, decision is "approve" or "reject", expiry is digits, signature is 64 hex characters
- Signature: recompute and compare using `hmac.compare_digest()`, never `==`
- Expiry: reject if `now >= expires_at`

For invalid tokens, return `("invalid", "", "")`. For expired tokens, return `("expired", claim_id, decision)` with parsed values.

**Test:** `test_a_changed_letter_is_refused()` verifies any character change invalidates the token. `test_a_link_signed_with_another_key_is_refused()` and `test_a_badly_formed_token_is_refused()` check signature and format validation. `test_an_expired_link_is_refused()` confirms expiry checking.

### FR4: Record decision atomically
`record_decision(conn, claim_id, new_status)` executes one UPDATE statement: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`. Return `True` if `rowcount == 1` (first click), `False` if `rowcount == 0` (already decided). Do not commit.

**Test:** `test_the_first_click_records_the_decision()` verifies the first click updates the database. `test_a_second_click_changes_nothing()` confirms a second click returns False and leaves the status unchanged. `test_a_claim_that_is_not_waiting_is_never_changed()` ensures claims with other statuses are never modified.

## Guardrails

**G1: Signature comparison is constant-time**  
Using `==` to compare signatures reveals how many characters matched through timing differences, enabling attackers to forge signatures character by character. The code enforces `hmac.compare_digest()` for all signature comparisons.

**G2: First decision is final**  
The WHERE clause `status = 'manager_review'` in the UPDATE ensures that once any decision is recorded, the status changes and no subsequent UPDATE can match. No read-then-write pattern is used, preventing race conditions where two simultaneous clicks both pass a status check before either writes.

**G3: Secret key never leaves approvals.py**  
`links.py` receives the key as a parameter but never reads, logs, or stores it. The key file `data/approval.key` is in `.gitignore` and is never staged or committed.

**G4: Transaction control stays with the caller**  
`record_decision()` performs no transaction operations (BEGIN, COMMIT, ROLLBACK, or isolation level changes). `approvals.py` wraps the call in `BEGIN IMMEDIATE` to prevent write conflicts, and commits or rolls back based on the result.

## How Requirements Will Be Tested

1. **Unit tests:** `uv run pytest tests/test_module5.py` runs the locked test suite covering all four functions and edge cases.

2. **Integration test:** `uv run pytest` confirms the new functions work with existing modules.

3. **Command-line test:** `uv run approvals.py list` shows approval links for a waiting claim, and `uv run approvals.py decide "<link>"` records the decision once and reports "already recorded" on subsequent attempts.

4. **Code quality:** `uv run check.py` validates code style and correctness.

5. **Secret safety:** `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` confirms no secrets in staged files, and `git check-ignore data/approval.key` confirms the key file is excluded.
