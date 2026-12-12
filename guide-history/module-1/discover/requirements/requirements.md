# Requirements: Gemini API Call Function

## Goal

Implement the `call_gemini(message_text, system_instruction)` function in `gemini_client.py` to reliably communicate with Google's Gemini AI model. The function must handle transient failures with automatic retries and report accurate token usage for cost tracking through LangSmith.

## Functional Requirements

### FR1: Make Gemini API Call
The function must call Google's Gemini API using the official `google-genai` SDK:
- Create a client with `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- Call `client.models.generate_content()` with:
  - `model=MODEL_NAME` (the given constant "gemini-3.5-flash-lite")
  - `contents=message_text` (the user's question)
  - `config=types.GenerateContentConfig(system_instruction=system_instruction)` (the desk's persona)
- Return the AI's text response

**Test:** Test file verifies the correct model, message text, and system instruction are sent.

### FR2: Extract Real Token Counts
The function must read token usage from Gemini's response and return it in the format the handler expects:
- Read `response.usage_metadata.prompt_token_count` → map to `input_tokens`
- Read `response.usage_metadata.candidates_token_count` → map to `output_tokens`  
- Read `response.usage_metadata.total_token_count` → map to `total_tokens`
- Never estimate or invent token counts (LangSmith's cost calculation depends on these real values)

**Test:** Test file checks that returned `usage_metadata` dict contains the exact values from the response, not made-up numbers.

### FR3: Measure Total Duration
The function must track how long the entire operation takes:
- Start timing before the first attempt
- Include time spent in retries and waits
- Return duration in seconds as a float
- This shows the real latency the user experiences

**Test:** Test file verifies duration is returned as a number >= 0.

### FR4: Retry on Failures
The function must handle transient failures (network issues, rate limits, model overload) with automatic retries:
- Retry on any exception (the Gemini SDK wraps various error types)
- Make at most 3 attempts total (1 initial + 2 retries)
- Wait between attempts using exponential backoff: 1 second, then 2 seconds (parameters: `multiplier=1, min=1, max=4`)
- If all 3 attempts fail, raise `GeminiAPIError` with message "Gemini API call failed after 3 attempts"

**Test:** Test file verifies that one failure is retried (2 total calls), and after 3 failures the function raises `GeminiAPIError` and stops trying.

### FR5: Handle Empty Responses
If Gemini returns a response with no text (empty string or None):
- Return empty string `""` for the `reply` field
- Do not treat this as an error
- The handler will decide how to present this to the user

**Test:** This edge case is implicitly tested - the function should not crash on empty responses.

### FR6: Return Complete Result
The function must return a dictionary with three keys:
```python
{
    "reply": str,              # The AI's answer text, or "" if none
    "usage_metadata": {        # Real token counts from Gemini
        "input_tokens": int,
        "output_tokens": int,
        "total_tokens": int
    },
    "duration": float          # Total seconds including retries
}
```

**Test:** Test file verifies the returned structure has all required fields with correct data types.

## Guardrails

### G1: API Key Security
**What must never happen:** The API key must never be exposed.
- Read the key only from `os.getenv("GEMINI_API_KEY")`
- Never print, log, or write the key to any file
- Let the environment (.env file) manage the key

**How code enforces it:** The key is passed directly to the client constructor and never stored in a variable or logged. The given code already uses `load_dotenv()` to read from `.env`.

**Test:** Manual verification - grep staged files before commit to ensure no keys leaked.

### G2: Preserve LangSmith Tracing
**What must never happen:** The `@traceable` decorator must not be removed or broken.
- Keep the decorator exactly as given
- Return the structure it expects (`usage_metadata` as a dict)
- LangSmith depends on this for cost tracking

**How code enforces it:** Only the function body changes; the decorator and signature stay untouched. The returned `usage_metadata` dict matches what the decorator reads for token counts.

**Test:** `uv run check.py` verifies LangSmith tracing is configured and working.

### G3: Fail Fast After Retries
**What must never happen:** The function must not retry forever or hang.
- Stop after exactly 3 attempts
- Raise `GeminiAPIError` so the handler can show a friendly message
- Use tenacity's `stop_after_attempt(3)` to enforce this limit

**How code enforces it:** The retry decorator automatically stops after 3 attempts and allows the exception to propagate, which we catch and re-raise as `GeminiAPIError`.

**Test:** Test file verifies exactly 3 calls are made when all fail, then `GeminiAPIError` is raised.

## Success Criteria

The requirement is complete when:
1. `uv run pytest tests/test_module1.py` - all tests pass
2. `uv run ask.py "What is FinnacleDesk?" --as E012` - prints a reply with real token counts > 0
3. `uv run check.py` - all checks pass
