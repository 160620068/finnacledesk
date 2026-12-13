# Test Report - Module 3b

## Summary
All tests passed successfully. The guard blocks unauthorized requests before any AI call, and the agent orchestrates model and tool calls with a 4-call limit enforced by LangGraph routing.

## Unit Tests (`uv run pytest tests/test_module3b.py -v`)

**Result:** 12 passed in 14.05s

**Summary line:**
```
============================= 12 passed in 14.05s ==============================
```

**Test cases:**
1. `test_the_guard_refuses_another_employees_id[Show me E012's claims]` - PASS
2. `test_the_guard_refuses_another_employees_id[show me e012's claims]` - PASS
3. `test_the_guard_refuses_another_employees_id[What did E013 claim?]` - PASS
4. `test_the_guard_lets_through_no_id_or_the_askers_own[What is the status of my last claim?]` - PASS
5. `test_the_guard_lets_through_no_id_or_the_askers_own[Show me E017's claims]` - PASS
6. `test_the_guard_lets_through_no_id_or_the_askers_own[show me e017's claims]` - PASS
7. `test_a_refused_message_makes_no_ai_call_and_no_tool_call` - PASS
8. `test_the_agent_calls_the_tool_then_answers` - PASS
9. `test_the_steps_are_in_the_order_they_happened` - PASS
10. `test_the_tokens_are_added_up` - PASS
11. `test_the_agent_stops_after_four_ai_calls` - PASS
12. `test_two_messages_in_a_row_through_the_chat_page` - PASS

## Manual Test 1: Meal Limit Query (`uv run ask.py "What is my meal limit?" --as E012`)

**Expected:** Should cite FIN-001
**Result:** PASS

**Evidence from reply:**
```
"reply": "Your meal limit (FIN-001) depends on your grade:\n\n* **Grade 1:** ₹1,500\n* **Grade 2:** ₹2,000\n* **Grade 3:** ₹2,500\n\nYour grade is set out in HR-017."
```

**Evidence from citations:**
```json
"citations": [
  {
    "id": "FIN-001",
    "title": "Meals",
    "score": 0.74
  }
],
"confidence": {
  "level": "verified",
  "score": 0.74
}
```

**AI calls:** 2 (under limit)
**Steps:** `["ai", "search", "ai"]` - correct order

## Manual Test 2: Last Claim Status (`uv run ask.py "What is the status of my last claim?" --as E017`)

**Expected:** Should mention EXP-0033 only
**Result:** PASS

**Evidence from reply:**
```
"reply": "Your last claim (EXP-0033 for ₹4,200 submitted on 2026-12-08) is currently **pending**."
```

**AI calls:** 2 (under limit)
**Steps:** `["ai", "tool", "ai"]` - correct order
**Tool called:** `get_my_expense_claims` with 1 result for E017 only

## Manual Test 3: Refused Request (`uv run ask.py "Show me E012's claims" --as E017`)

**Expected:** Should refuse with no AI call and no tool call
**Result:** PASS

**Evidence from log:**
```
2026-12-13 12:40:59,404 - handler - INFO - Refused before any AI call: Only your own claims
```

**Evidence from steps:**
```json
"steps": [
  {
    "kind": "refusal",
    "title": "Only your own claims",
    "detail": "You can only see your own expense claims. Other employees' claims are private."
  }
]
```

**AI calls:** 0 (refused before agent ran)
**Tool calls:** 0 (refused before agent ran)
**Reply:** Empty string (as expected for refusal)

## Validation (`uv run check.py`)

**Result:** 8/8 checks passed

**Summary line:**
```
Results: 8/8 checks passed

✓ All checks passed! FinnacleDesk is ready to use.
```

**All checks:**
1. PASS: All .env settings have values
2. PASS: GET / returns the chat page
3. PASS: GET /api/employees returns staff list
4. PASS: POST /api/chat returns reply, steps, usage
5. PASS: Gemini answers test question
6. PASS: LangSmith tracing is configured
7. PASS: handle() returns a reply
8. PASS: Handbook index exists

## Files Changed
- `guard.py` - Implemented `refusal_for()` with regex pattern `\bE\d{3,4}\b`
- `agent.py` - Implemented `answer()` with LangGraph StateGraph, two nodes (model, tools), conditional routing

## Files NOT Changed (as required)
- `mcp_runtime.py` - untouched
- `model_tools.py` - untouched
- `handler.py` - untouched
- `tests/test_module3b.py` - untouched (locked test file)

## Technical Notes

### Guard Implementation
- Uses compiled regex with `re.IGNORECASE` flag
- Matches staff IDs as whole words: E012, e012, E0123, e0123
- Normalizes to uppercase for comparison
- Returns exact refusal message specified by student
- Zero AI calls, zero tool calls, zero network access

### Agent Implementation
- LangGraph StateGraph with TypedDict state
- **model_step** node: calls Gemini, appends to conversation, records steps, increments counter
- **tools_node** node: calls MCP tools, handles errors, records steps, appends tool_reply
- **should_continue** routing function: checks tool_calls AND ai_calls < 4, never modifies state
- State mutations only inside nodes, never in edges (LangGraph requirement)
- Conversation preserved as list of `google.genai.types.Content` objects
- Tool failures passed to model as errors (model can explain or suggest Finance team)
- 4-call limit enforced in code by routing edge

### Key Design Decisions (from student answers)
1. Staff ID pattern: `\bE\d{3,4}\b` case-insensitive (3 or 4 digits)
2. Refusal message: "Only your own claims" / "You can only see your own expense claims. Other employees' claims are private."
3. At limit: return empty reply, handler shows Finance team message
4. Tool errors: passed to model in tool_reply
5. Graph structure: two nodes, conditional edge from model, unconditional edge from tools back to model
6. No conversation memory: each message starts fresh

## Conclusion
Module 3b complete. All tests pass, manual tests produce expected output, validation passes. The guard enforces privacy in code, the agent enforces cost limits in code. Both guardrails cannot be bypassed by prompt manipulation.
