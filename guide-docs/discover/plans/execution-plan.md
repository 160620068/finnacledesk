# Execution Plan: Gemini API Call Implementation

## Overview
This plan implements the `call_gemini()` function body in `gemini_client.py`. Everything else in the project already works - we're filling in the one missing piece.

## Files to Change

### 1. `gemini_client.py`
**What changes:** Replace the `raise NotImplementedError` line in the `call_gemini()` function body with the working implementation.

**What stays the same:** 
- All imports at the top
- The `MODEL_NAME` constant
- The `GeminiAPIError` class definition
- The `@traceable` decorator line
- The function signature and docstring

**Implementation approach:**
- Add a retry decorator from tenacity above the function (after `@traceable`)
- Measure start time before the API call
- Create the Gemini client with the API key from environment
- Call the model with the message and system instruction
- Extract token counts from the response's `usage_metadata`
- Calculate duration
- Return the structured result
- If all retries fail, catch the exception and raise `GeminiAPIError`

## Tests to Run

### Unit Tests (Module 1)
Run `uv run pytest tests/test_module1.py` to verify:
- The function returns Gemini's answer
- Token counts are real (not made up)
- Message and system instruction are sent correctly
- Duration is tracked
- Failed calls are retried
- After 3 failures, it raises `GeminiAPIError`

The live test (marked `@pytest.mark.live`) is skipped unless `RUN_LIVE=1` is set.

### Integration Tests
1. **CLI test:** Run `uv run ask.py "What is FinnacleDesk?" --as E012` to verify end-to-end flow through the handler
2. **Setup check:** Run `uv run check.py` to verify all system components work together

### Chat Page Test
Test the POST /api/chat endpoint using a simple curl command or by starting the server and using the UI:
```powershell
# Start server: uv run uvicorn main:app
# Then test: Invoke-WebRequest with JSON body
```

## What We Will NOT Do

- **Not changing given files:** `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, and `tests/test_module1.py` are locked and working
- **Not adding new features:** No conversation history (that's Module 3), no image support (future module), no streaming
- **Not changing dependencies:** The versions in `pyproject.toml` stay as given
- **Not modifying the decorator:** The `@traceable` line stays exactly as written
- **Not adding extra error handling:** Beyond the retry logic, let exceptions propagate naturally

## Work Units

This is a single unit of work:
1. Implement `call_gemini()` function body (~25 lines of code)
2. Run all tests to verify
3. Test through CLI and check.py

Estimated time: One implementation cycle with testing.
