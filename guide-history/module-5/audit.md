# Module 5 Audit Trail

## Start, 2026-12-14T09:50:57Z
**Student said:**
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how a person stays in charge of an AI system's decisions, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. In Module 4, claims that can't be approved automatically are marked for the manager's review. In this module the manager decides them, by opening an Approve or a Reject link and pressing Confirm.

Two things must be true, and both are enforced in code. A link can't be forged or altered: each one carries an HMAC-SHA256 signature made with a secret key that only the desk holds, so changing a single character breaks it. And only the first decision counts: if the manager clicks Approve twice, or Approve and then Reject, the second click changes nothing, even if both arrive at the same moment.

Those two pieces are mine: four functions in `links.py`.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `links.py`: the four empty functions, `sign()`, `make_token()`, `check_token()` and `record_decision()`. Their docstrings are the contract, including the token's exact form.

- `approvals.py`: holds the secret key in `data/approval.key`, stores each link's expiry, and calls your functions. Its commands `uv run approvals.py list` and `uv run approvals.py decide "<link>"` test the links from the terminal.

- `approval_pages.py`: the manager's pages, `/manager` and `/approve`.

- `tests/test_module5.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill in the four functions in `links.py`.

</task>

<rules>

- Use Python's `hmac` and `hashlib` modules for the signature, and compare signatures with `hmac.compare_digest`, never `==`, so the time taken doesn't reveal how much of a forged signature was right.

- "First click wins" is one guarded UPDATE whose WHERE clause includes `status = 'manager_review'`; its row count says whether this click was first. Don't read the status first and then write: two clicks at the same moment could both pass the read.

- `record_decision()` doesn't commit; `approvals.py` runs it inside its own transaction.

- Never print, log or commit the key. `data/approval.key` is already in `.gitignore`.

- Change only `links.py`.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module5.py` passes.

2. `uv run pytest` passes every test, including the earlier modules'.

3. `uv run approvals.py list` shows a waiting claim with an Approve and a Reject link (Sneha's RC-10, filed in Module 4's done checks). If the list is empty because you already decided that claim earlier in this module, don't file anything: quote the output you printed then. Only if no claim has been waiting at any point, file it first: `uv run ask.py --receipt receipts/RC-10.png --as E013`, then `uv run ask.py "Yes, file it" --as E013`.

4. `uv run approvals.py decide "<the Approve link>"` prints "Decision recorded: approved", and running it again prints "Decision already recorded".

5. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the four functions in `links.py`; suggest anything more at the end in one line instead of building it.

</how_we_work>
```

**Done:** Read the given files (`links.py`, `approvals.py`, `approval_pages.py`, `tests/test_module5.py`) and the G.U.I.D.E. workflow. Created `guide-state.md` and `audit.md`.

**Decision:** Starting Module 5. The task is to fill in four functions in `links.py` to implement signed approval links with HMAC-SHA256 and "first click wins" logic. Moving to Requirements stage.

## Requirements - Questions, 2026-12-14T09:58:50Z
**Student said:** "Q1:- B - Validate that the claim ID matches the EXP-\d+ pattern exactly. Reject any claim ID that does not follow this format.

Q2:- A - Return the parsed claim_id and decision for an expired token. At or after the expiry, the token is expired. For an invalid token, return empty strings for both.

Q3:- A - Return ("invalid", "", "") immediately if the expiry is not valid digits or the token is malformed or empty. Validate the token's form and signature before checking expiry.

Q4:- A - Validate that the signature contains exactly 64 hexadecimal characters. Reject malformed signatures. Sign the first three parts (claim ID, decision and expiry) joined by dots using HMAC-SHA256. Always compare signatures using hmac.compare_digest(), never ==.

Q5:- A - Let approvals.py control the transaction entirely. record_decision() must not start a separate transaction, change the isolation level or commit.

Q6:- A - Use one guarded UPDATE with WHERE claim_id = ? AND status = 'manager_review'. Return whether cursor.rowcount == 1. Do not perform a separate read before or after the UPDATE. approvals.py manages the transaction and commits.

I have provided all the answer now plz proceed ahead"

**Done:** Received answers to all 6 questions. All answers align with the recommended options.

**Decision:** Answers confirm: strict claim ID validation (EXP-\d+), expired tokens return parsed data, invalid tokens return empty strings, 64-hex signature validation with constant-time compare, no transaction control in record_decision(), and atomic UPDATE with rowcount check. Writing requirements document next.

## Requirements - Approval, 2026-12-14T10:02:37Z
**Student said:** "i have checked plz proceed ahead"

**Done:** Requirements approved. Document defines goal, 4 functional requirements (sign, make_token, check_token, record_decision), 4 guardrails (constant-time comparison, first click wins, key security, transaction control), and 5 test methods.

**Decision:** Requirements complete and approved. Moving to Execution Plan stage.

## Execution Plan - Approval, 2026-12-14T10:03:42Z
**Student said:** "Plz Proceed ahead"

**Done:** Execution plan approved. Plan modifies only links.py with four functions (sign, make_token, check_token, record_decision). No changes to given files or locked tests. One work unit.

**Decision:** Execution plan complete and approved. Moving to Code Generation Plan stage.

## Code Generation Plan - Approval, 2026-12-14T10:04:47Z
**Student said:** "Plz Proceed ahead"

**Done:** Code generation plan approved. 12 steps with checkboxes covering imports, four function implementations with hmac.compare_digest and guarded UPDATE, all test runs, and test report.

**Decision:** Code generation plan complete and approved. Moving to Code and Test Run stage.

## Code and Test Run - Complete, 2026-12-14T10:46:40Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message "Module 5: the manager decides"."

**Done:** Implemented all four functions in links.py: sign() with HMAC-SHA256, make_token() joining parts with signature, check_token() with regex validation and hmac.compare_digest(), record_decision() with guarded UPDATE. All tests pass: Module 5 (9/9), full suite (59/59), approvals.py commands work correctly (first click records, second reports already recorded), check.py passes (9/9).

**Decision:** Code and test run complete. All success criteria met. Moving to Finish stage.

## Finish, 2026-12-14T10:47:48Z
**Student said:** (Approved to proceed to commit after done checks completed)

**Done:** Updated guide-state.md and audit.md. Staged all files with `git add -A`. Key check with `git grep --cached -lE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` found no keys (exit code 1, no matches). Verified `data/approval.key` is in .gitignore with `git check-ignore data/approval.key` (prints: data/approval.key). Committed with message "Module 5: the manager decides" (8 files changed, 619 insertions). Working tree is clean.

**Decision:** Module 5 complete.
