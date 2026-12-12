# Requirements Verification Questions

Before writing the formal requirements, I need to verify a few details about the implementation.

## Q1: Retry Behavior
When Gemini returns an error (like 503 overloaded), should we retry on **any exception** or only specific ones?

**Options:**
- A) Retry on any exception (RuntimeError, network errors, etc.) ✓ **Recommended**
- B) Only retry on specific HTTP 5xx status codes
- C) Only retry on rate limit or overload errors
- D) Other (please describe)

**Why I recommend A:** The tests show a generic `RuntimeError("503 The model is overloaded")`, and production systems commonly retry on any transient failure. Gemini SDK wraps different errors, so catching all exceptions is safer.

[Answer]: A

---

## Q2: Token Count Mapping
The response has `usage_metadata` with `prompt_token_count`, `candidates_token_count`, and `total_token_count`. Should I map these to:

**Options:**
- A) `{"input_tokens": prompt_token_count, "output_tokens": candidates_token_count, "total_tokens": total_token_count}` ✓ **Recommended**
- B) Use different names
- C) Include additional metadata
- D) Other (please describe)

**Why I recommend A:** This matches what `handler.py` expects when it reads `tokens["input_tokens"]`, `tokens["output_tokens"]`, and `tokens["total_tokens"]`.

[Answer]: A

---

## Q3: Empty Response Handling
If Gemini returns a response with no text (empty or None), should I:

**Options:**
- A) Return an empty string `""` for the reply field ✓ **Recommended**
- B) Raise a GeminiAPIError
- C) Return a default message like "No response"
- D) Other (please describe)

**Why I recommend A:** The docstring says `reply: the answer's text ("" if there is none)`, and an empty reply is better handled by the caller than treating it as an error.

[Answer]: A

---

## Q4: Duration Measurement
Should the duration include the time spent in retries?

**Options:**
- A) Yes, measure total time including all retry attempts ✓ **Recommended**
- B) No, only measure the successful call's time
- C) Return both total time and successful call time
- D) Other (please describe)

**Why I recommend A:** From an observability perspective, the total time (including waits and retries) matters most for understanding real latency. This is what LangSmith and the user will see.

[Answer]: A

---

## Q5: Retry Wait Times
The rules say `wait_exponential(multiplier=1, min=1, max=4)`. This means:
- 1st retry: wait 1 second (min)
- 2nd retry: wait 2 seconds (exponential backoff)
- 3rd attempt would wait 4 seconds (max), but we stop after attempt 3

Is this correct?

**Options:**
- A) Yes, this matches the requirements ✓ **Recommended**
- B) Wait should be different
- C) Other (please describe)

**Why I recommend A:** This follows standard exponential backoff and matches the rules exactly.

[Answer]: A

---

## Q6: Error Message Content
When all retries fail and I raise `GeminiAPIError`, what should the message say?

**Options:**
- A) A generic message like "Gemini API call failed after 3 attempts" ✓ **Recommended**
- B) Include the original error details
- C) Include retry count and timing information
- D) Other (please describe)

**Why I recommend A:** The handler turns this into a friendly user message, so the technical details aren't needed. A short, clear message is sufficient for logging.

[Answer]: A

---

## Assumptions

Based on the code I've read, I'm making these assumptions:

1. **API key is always available:** The code assumes `GEMINI_API_KEY` exists in `.env`. If it's missing, the error will surface when creating the client. I won't add extra validation for this.

2. **Model name is correct:** `MODEL_NAME = "gemini-3.5-flash-lite"` is given and I'll use it as-is.

3. **LangSmith integration works automatically:** The `@traceable` decorator is already configured. I just need to return the right structure with `usage_metadata` as a dict.

4. **Response structure is consistent:** Gemini's response will always have a `text` attribute and `usage_metadata` with the three token count fields.

5. **No special handling for context windows:** If the message is too long, Gemini will return an error, which will be caught and retried (then raised as GeminiAPIError after 3 attempts).

**Student approved all recommended options (A) for all questions.**
