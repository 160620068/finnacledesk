# Module 5: Execution Plan

## Files to Change

### `links.py` (modify)
Implement the four empty functions:

1. **`sign(payload, key)`** - Use `hmac.new()` with `hashlib.sha256` to create HMAC-SHA256 signature. Convert payload string to UTF-8 bytes. Return `.hexdigest()` as 64 lowercase hex characters.

2. **`make_token(claim_id, decision, expires_at, key)`** - Join claim_id, decision, and expires_at with dots. Call `sign()` on this payload. Append signature as fourth part separated by dot.

3. **`check_token(token, key, now)`** - Split token by dots. Validate format using regex for claim_id (`^EXP-\d+$`), check decision in {"approve", "reject"}, verify expiry is digits, verify signature is 64 hex chars. Recompute signature on first three parts and compare using `hmac.compare_digest()`. Check if `now >= int(expires_at)` for expiry. Return appropriate tuple based on validation results.

4. **`record_decision(conn, claim_id, new_status)`** - Execute `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'` with parameters. Check `cursor.rowcount == 1` to determine if this was the first click. Return boolean. Do not commit.

## Tests to Write

No new test files needed. The locked test file `tests/test_module5.py` covers all scenarios:
- Signature generation correctness
- Token creation and validation
- Format validation (changed letters, wrong key, bad form)
- Expiry checking
- First click records decision
- Second click changes nothing
- Non-waiting claims are never changed

## Tests to Run

1. `uv run pytest tests/test_module5.py` - Module 5 unit tests
2. `uv run pytest` - All tests including earlier modules
3. `uv run approvals.py list` - Shows waiting claim with links
4. `uv run approvals.py decide "<approve_link>"` - Records decision (first time)
5. `uv run approvals.py decide "<approve_link>"` - Reports already recorded (second time)
6. `uv run check.py` - Code quality validation

## What Will Not Be Done

- No changes to `approvals.py`, `approval_pages.py`, or any other given files
- No changes to the locked test file `tests/test_module5.py`
- No new web routes or UI changes
- No changes to the database schema (claims table already exists)
- No additional logging (approvals.py handles all logging)
- No configuration changes (key path and storage handled by approvals.py)
- No filing of new test claims unless RC-10 is missing from earlier module work

## Work Units

**Unit 1: Implement the four functions in links.py**
- Write sign() using hmac and hashlib
- Write make_token() by joining parts and calling sign()
- Write check_token() with format validation, signature verification, and expiry check
- Write record_decision() with guarded UPDATE and rowcount check
- Run all tests and verify success criteria
