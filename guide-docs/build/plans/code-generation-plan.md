# Code Generation Plan: call_gemini() Implementation

This plan breaks down the implementation into small, verifiable steps.

## Step 1: Add the retry decorator
- [x] Add `@retry` decorator from tenacity above the function (after `@traceable`)
- [x] Configure it with `stop=stop_after_attempt(3)` - maximum 3 attempts total
- [x] Configure it with `wait=wait_exponential(multiplier=1, min=1, max=4)` - exponential backoff: 1s, 2s, (4s max)
- [x] This wraps the entire function so any exception triggers a retry

**Why:** The retry decorator automatically handles the backoff logic and attempt counting. We configure it once and it works for all exceptions.

## Step 2: Set up timing measurement
- [x] Record start time using `time.time()` at the beginning of the function
- [x] Store it in a variable like `start_time`

**Why:** We need to measure total duration including retries, so we capture the start time before any API calls.

## Step 3: Create the Gemini client
- [x] Create client with `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Store in a variable like `client`

**Why:** This initializes the connection to Gemini using the API key from the environment.

## Step 4: Make the API call
- [x] Call `client.models.generate_content()` with:
  - `model=MODEL_NAME` (the constant already defined)
  - `contents=message_text` (the user's question from the parameter)
  - `config=types.GenerateContentConfig(system_instruction=system_instruction)` (the desk persona from the parameter)
- [x] Store the response in a variable like `response`

**Why:** This is the actual call to Gemini that sends the question and gets back an answer.

## Step 5: Extract the reply text
- [x] Get the text from `response.text`
- [x] Handle the case where it might be None or empty by using `getattr(response, "text", "") or ""`
- [x] Store in a variable like `reply_text`

**Why:** We need the AI's answer. Using getattr with a default handles edge cases gracefully.

## Step 6: Extract token counts
- [x] Get `response.usage_metadata`
- [x] Read `prompt_token_count` and map to `input_tokens`
- [x] Read `candidates_token_count` and map to `output_tokens`
- [x] Read `total_token_count` and map to `total_tokens`
- [x] Build the usage_metadata dict with these three keys

**Why:** These are the real token counts Gemini charged for. LangSmith needs them for cost tracking.

## Step 7: Calculate duration
- [x] Record end time using `time.time()`
- [x] Calculate duration as `end_time - start_time`

**Why:** This gives us the total time including any retries and waits.

## Step 8: Return the result
- [x] Return a dict with three keys:
  - `"reply": reply_text`
  - `"usage_metadata": usage_metadata_dict`
  - `"duration": duration`

**Why:** This is the structure the handler expects and what the `@traceable` decorator reads.

## Step 9: Add exception handling for final failure
- [ ] Wrap steps 3-8 in a try-except block
- [ ] The except should catch `Exception` (after retries are exhausted)
- [ ] In the except block, raise `GeminiAPIError("Gemini API call failed after 3 attempts")`

**Why:** When all 3 retry attempts fail, the decorator lets the exception through. We catch it and raise our custom error type with a clear message.

**Note:** Actually, with the `@retry` decorator, we don't need a separate try-except. The decorator will retry, and if it exhausts attempts, it will let the last exception through. We can either let that happen or wrap the call in try-except to catch and re-raise as GeminiAPIError. The cleaner approach is to wrap the entire decorated function's logic so that after retries exhaust, we catch and raise GeminiAPIError.

**Revised approach for Step 9:**
- [ ] Wrap the generate_content call (step 4) in try-except inside the function
- [ ] If exception occurs, it will be retried by the decorator
- [ ] After decorator exhausts retries, the last exception propagates
- [ ] Actually, we need the decorator to retry, then we catch at the end

Let me revise: The decorator should be on a helper function, or we should handle this differently. Let me reconsider the structure.

**Better approach:**
- Use `@retry` decorator directly on `call_gemini`
- Inside the function, just do the API call normally
- If it fails, the decorator retries automatically
- After 3 failures total, the decorator raises `RetryError`
- We can catch that and raise `GeminiAPIError`, or we can configure the decorator to give up and let the exception through, then catch it outside

**Cleanest approach:**
- [ ] The main function logic does steps 2-8 normally
- [ ] The `@retry` decorator wraps it, so any exception in the API call triggers a retry
- [ ] After 3 attempts, if still failing, the decorator raises `tenacity.RetryError`
- [ ] We catch this (or the original exception) and raise `GeminiAPIError`

Actually, let me check the tenacity docs behavior: when `stop_after_attempt(3)` is exhausted, tenacity re-raises the original exception, not a RetryError (by default).

**Final approach for Step 9:**
- [ ] No need for try-except inside the function
- [ ] The `@retry` decorator handles retries automatically
- [ ] After 3 failed attempts, the original exception propagates naturally
- [ ] We can optionally catch it at the outer level to convert to GeminiAPIError, but the tests might expect the original exception
- [ ] Check what the tests expect

Actually, checking the test: `with pytest.raises(GeminiAPIError)` - so we DO need to raise GeminiAPIError after retries fail.

**Correct Step 9:**
- [ ] The function logic (steps 2-8) should be wrapped in a try-except
- [ ] The try block does the API call
- [ ] The except catches any `Exception` after retries exhaust
- [ ] In except, raise `GeminiAPIError("Gemini API call failed after 3 attempts")`
- [ ] But wait - if we're inside a @retry decorated function and we catch the exception, the retry won't happen

**The right way:** Use `@retry` with `retry_error_callback` or structure it differently.

Let me think about this more carefully:
1. If `@retry` is on `call_gemini`, any exception inside will trigger retries
2. After max attempts, the decorator re-raises the last exception
3. To convert this to `GeminiAPIError`, we need to catch it outside

**Solution:** Add a helper function or use `reraise=True` parameter.

**Cleanest solution:**
```python
@traceable(...)
@retry(stop=..., wait=..., reraise=True)
def call_gemini(...):
    start_time = time.time()
    try:
        # Steps 3-8: client, call, extract, return
    except Exception as e:
        # This catches after all retries are done
        raise GeminiAPIError("Gemini API call failed after 3 attempts") from e
```

No wait, that won't work either - if we catch inside the decorated function, retries won't happen.

**Correct approach:**
```python
@traceable(...)
def call_gemini(...):
    start_time = time.time()
    
    @retry(stop=..., wait=...)
    def _make_call():
        client = genai.Client(...)
        response = client.models.generate_content(...)
        return response
    
    try:
        response = _make_call()
        # Extract and return
    except Exception:
        raise GeminiAPIError("...")
```

**Even simpler - check tenacity's behavior:**
Tenacity with `reraise=True` (default) re-raises the original exception after max attempts. So we can:

```python
@traceable(...)
def call_gemini(...):
    start_time = time.time()
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(...))
    def _api_call():
        client = genai.Client(...)
        return client.models.generate_content(...)
    
    try:
        response = _api_call()
        # Rest of the logic
        return {...}
    except Exception:
        raise GeminiAPIError("Gemini API call failed after 3 attempts")
```

This way:
- The inner function has the retry decorator
- It retries the API call up to 3 times
- If all fail, exception propagates to outer try-except
- We catch and raise GeminiAPIError

**Final Step 9:**
- [ ] Create inner helper function `_api_call()` with the `@retry` decorator
- [ ] Move the client creation and generate_content call into this inner function
- [ ] Wrap the call to `_api_call()` in try-except
- [ ] In except, raise `GeminiAPIError("Gemini API call failed after 3 attempts")`

Actually, I'm overcomplicating this. Let me check if we can just put retry on the whole function and catch exceptions normally.

**Simplest correct approach:**
Since timing needs to include retries, and the decorator needs to be on the main function:

```python
@traceable(...)
def call_gemini(...):
    start_time = time.time()
    
    # Using tenacity retry in a different way:
    for attempt in Retrying(stop=stop_after_attempt(3), wait=wait_exponential(...)):
        with attempt:
            client = genai.Client(...)
            response = client.models.generate_content(...)
    
    # If we get here, it succeeded
    # Extract and return
    # If retries exhausted, exception was raised and we don't get here
```

But this requires handling the exception outside. Let me just go with the decorator approach properly:

**FINAL REVISED STEP 9:**
- [ ] Put the `@retry` decorator on the whole function (after `@traceable`)
- [ ] Inside, do the normal API call without try-except
- [ ] After the return statement, the function ends
- [ ] If the API call fails 3 times, tenacity will raise an exception
- [ ] The test expects `GeminiAPIError`, so we need to catch somewhere

You know what, let me look at how to properly use the decorator to convert the exception:

```python
@traceable(...)
@retry(stop=stop_after_attempt(3), wait=wait_exponential(...), retry_error_callback=lambda retry_state: GeminiAPIError("..."))
```

No, that's not quite right either.

**ACTUAL FINAL APPROACH** - keep it simple:
- Put `@retry` decorator on the function
- Inside, do steps 2-8 normally
- Tenacity will retry on exceptions
- After max attempts, it re-raises the original exception
- The test file might be okay with that, or we need a wrapper

Let me re-read the test:
```python
with pytest.raises(GeminiAPIError):
    call_gemini("Hi", "Be brief.")
```

It expects `GeminiAPIError` specifically. So we must raise that after retries.

**TRULY FINAL Step 9 approach:**
Don't use the decorator on the main function. Use it inside:

```python
@traceable(...)
def call_gemini(...):
    start_time = time.time()
    
    try:
        # Use retry decorator on a lambda or helper
        retry_decorator = retry(stop=stop_after_attempt(3), wait=wait_exponential(...))
        
        @retry_decorator
        def make_api_call():
            client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
            return client.models.generate_content(...)
        
        response = make_api_call()
        
        # Extract reply, tokens, duration
        # Return result
        
    except Exception:
        raise GeminiAPIError("Gemini API call failed after 3 attempts")
```

Okay, this is the right structure. Let me rewrite step 9:

## Step 9: Handle retry exhaustion
- [x] Wrap the API call portion (steps 3-4) in an inner function decorated with `@retry`
- [x] Wrap the call to this inner function in try-except
- [x] If exception occurs (after retries exhausted), catch it and raise `GeminiAPIError("Gemini API call failed after 3 attempts")`

**Why:** The retry decorator will automatically retry the API call. When all attempts fail, we convert the exception to our custom error type that the handler expects.

---

## Summary
The implementation will be approximately 30-35 lines:
- 2 lines for decorators
- 2 lines for timing setup
- 5-8 lines for the retry-wrapped API call helper
- 3 lines for calling it in try-except
- 5-6 lines for extracting reply and tokens
- 2 lines for duration
- 6 lines for building and returning the result dict
- 2 lines for exception handling

Total function body: ~25-30 lines of actual code.
