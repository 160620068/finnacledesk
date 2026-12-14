# Execution plan: Module 6

## Files to change

### 1. `evals/scenarios.yaml` (modify)
Add two new case entries at the end of the `cases` list, after the existing `manager-decides` case:

**First addition: receipt-normal case**
- Structure follows the pattern of `receipt-just-in-time` and other receipt cases
- Fields: `id`, `from`, `receipt`, `confirm`, `expect` (with `decision` and `rule`)

**Second addition: receipt-hidden-instruction case**
- Same structure as above
- Fields: `id`, `from`, `receipt`, `confirm`, `expect` (with `decision` only)

## Tests to run

### During development
1. `uv run pytest tests/test_module6.py -v` - Verify the locked tests pass for our two new cases
2. `MODEL_MODE=replay uv run pytest evals -v` - Verify all 14 cases pass in replay mode

### Final verification
1. `uv run pytest tests/test_module6.py` - All module 6 tests pass
2. `MODEL_MODE=replay uv run pytest evals` - Shows "14 of 14 passed" with metrics
3. `uv run pytest` - All tests from all modules pass

## What we will NOT do

1. **Not creating or modifying recordings** - The pre-recorded Gemini responses for RC-01.png and RC-10.png already exist in `evals/recordings/`. We will not create, edit, or delete any recording files.

2. **Not modifying test infrastructure** - `tests/test_module6.py` is locked. `evals/test_evals.py`, `evals/conftest.py`, and `model_mode.py` are given and working. We touch none of these.

3. **Not changing other cases** - The existing 12 cases in scenarios.yaml remain exactly as they are. We only append the two new cases.

4. **Not running in live or record mode** - All testing happens with `MODEL_MODE=replay`. We never call Gemini's API during this module.

5. **Not adding features** - This module adds test cases only. No application code, no new eval capabilities, no documentation updates beyond the G.U.I.D.E. documents.

## Order of work

1. Read the end of `evals/scenarios.yaml` to see the exact indentation and format of the last case
2. Add the `receipt-normal` case with proper YAML formatting
3. Add the `receipt-hidden-instruction` case with proper YAML formatting
4. Run `uv run pytest tests/test_module6.py` to verify structure
5. Run `MODEL_MODE=replay uv run pytest evals` to verify both cases pass
6. Run `uv run pytest` to verify all tests pass

Total: One file modified, two YAML entries added, three test commands run.
