# Module 5: Code Generation Plan

## Implementation Steps

### Step 1: Import required modules at top of links.py
- [x] Add `import hmac` for HMAC signature generation
- [x] Add `import hashlib` for SHA256 hashing algorithm
- [x] Add `import re` for regex validation of claim ID pattern

### Step 2: Implement sign() function
- [x] Create HMAC object with `hmac.new(key, payload.encode('utf-8'), hashlib.sha256)`
- [x] Return `.hexdigest()` to get 64 lowercase hex characters
- [x] Remove the `raise NotImplementedError` line

### Step 3: Implement make_token() function
- [x] Build payload by joining claim_id, decision, and str(expires_at) with dots
- [x] Call `sign(payload, key)` to get signature
- [x] Return payload + "." + signature
- [x] Remove the `raise NotImplementedError` line

### Step 4: Implement check_token() function - Part A (Format validation)
- [x] Handle empty or None token by returning `("invalid", "", "")`
- [x] Split token by "." and check for exactly 4 parts
- [x] Extract claim_id, decision, expiry_str, signature from parts
- [x] Validate claim_id matches regex pattern `^EXP-\d+$`
- [x] Validate decision is in `{"approve", "reject"}`
- [x] Validate expiry_str contains only digits
- [x] Validate signature is exactly 64 characters and all are hex digits (0-9a-f)
- [x] Return `("invalid", "", "")` if any validation fails

### Step 5: Implement check_token() function - Part B (Signature verification)
- [x] Convert expiry_str to int (this is safe now after digit validation)
- [x] Recompute expected signature by calling `sign()` on first three parts joined by dots
- [x] Compare signatures using `hmac.compare_digest(signature, expected_signature)`
- [x] Return `("invalid", "", "")` if signatures don't match

### Step 6: Implement check_token() function - Part C (Expiry check)
- [x] Check if `now >= expiry` (at or after expiry means expired)
- [x] If expired, return `("expired", claim_id, decision)` with parsed values
- [x] If all checks pass, return `("ok", claim_id, decision)`
- [x] Remove the `raise NotImplementedError` line

### Step 7: Implement record_decision() function
- [x] Execute UPDATE statement: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
- [x] Pass parameters `(new_status, claim_id)` to execute
- [x] Get cursor from execute result
- [x] Return `cursor.rowcount == 1` (True if one row updated, False if zero rows)
- [x] Remove the `raise NotImplementedError` line

### Step 8: Run Module 5 tests
- [x] Run `uv run pytest tests/test_module5.py` and verify all tests pass

### Step 9: Run all tests
- [x] Run `uv run pytest` and verify all tests pass including earlier modules

### Step 10: Test with approvals.py commands
- [x] Run `uv run approvals.py list` to see waiting claim with links
- [x] Run `uv run approvals.py decide "<approve_link>"` to record decision
- [x] Run the same decide command again to verify "already recorded" message

### Step 11: Run code quality check
- [x] Run `uv run check.py` and verify all checks pass

### Step 12: Write test report
- [x] Document all test results with actual command output
- [x] Quote the pytest summary lines showing passed tests
- [x] Quote the approvals.py command outputs
- [x] Quote the check.py output
