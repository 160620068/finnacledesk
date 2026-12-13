# Requirement Verification Questions - Module 3b

## Question 1: Staff ID pattern matching
When detecting staff IDs to enforce the guardrail, should the guard:
- **A) Match only exact patterns E### (e.g., E012, e012) with exactly 3 digits** ✓ Recommended
- B) Match E followed by any number of digits (E1, E12, E012, E0123)
- C) Match with optional spaces or punctuation (E 012, E-012)
- D) Other (please describe)

**Why A:** The employee CSV shows all IDs follow E### format with exactly 3 digits. This prevents false positives from words like "example" or "e1" in natural text.

[Answer]: D. Match the letter E, uppercase or lowercase, followed by exactly three or four digits as a whole word. Use the regex \bE\d{3,4}\b with case-insensitive matching. D. Match the letter E, uppercase or lowercase, followed by exactly three or four digits as a whole word. Use the regex \bE\d{3,4}\b with case-insensitive matching.

---

## Question 2: Mixed case in staff IDs
The task says "E012 or e012" - should the guard:
- **A) Accept both uppercase and lowercase (E012, e012, E012, etc.) by normalizing to uppercase** ✓ Recommended
- B) Only match exact case-sensitive patterns as written
- C) Other (please describe)

**Why A:** Users naturally type in different cases. The test file shows both "E012" and "e012" should be caught.

[Answer]: A A

---

## Question 3: Refusal message tone
When refusing a request about another employee's data, the message should be:
- **A) Professional and brief: "Access denied. You can only view your own expense data."** ✓ Recommended
- B) Apologetic: "I'm sorry, but I cannot show you another employee's information..."
- C) Technical: "Authorization failed: insufficient permissions for employee E012"
- D) Other (please describe)

**Why A:** Matches the help desk's direct, helpful tone shown in the system instruction. Clear without over-explaining.

[Answer]: D. Use the following exact refusal message:  
Title: Only your own claims  
Reason: You can only see your own expense claims. Other employees' claims are private.  
Do not repeat the other employee's ID. The refusal must happen before any AI or tool call. D. Use the following exact refusal message:
Title: Only your own claims
Reason: You can only see your own expense claims. Other employees' claims are private.
Do not repeat the other employee's ID. The refusal must happen before any AI or tool call.

---

## Question 4: Agent loop termination behavior
When the agent reaches 4 AI calls without getting a final answer, it should:
- **A) Return empty reply ("") with all steps recorded** ✓ Recommended
- B) Return a fallback message like "Unable to complete request"
- C) Return the last tool result as text
- D) Other (please describe)

**Why A:** The test expects `result["reply"]` to be empty when stopped at the limit. The handler then shows "I couldn't answer that here. Please contact the Finance team."

[Answer]: A A

---

## Question 5: Tool failure handling
When a tool call fails (raises an exception), the agent should:
- **A) Pass the error back to the model in tool_reply() so it can explain or try another approach** ✓ Recommended
- B) Stop immediately and return the error to the user
- C) Retry the same tool call once
- D) Other (please describe)

**Why A:** `model_tools.tool_step()` already handles formatting failures. Giving the error to the model lets it explain or suggest contacting Finance.

[Answer]: A A

---

## Question 6: StateGraph structure
The LangGraph StateGraph should have:
- **A) Two nodes (model_step, tool_step) and one conditional edge from model_step** ✓ Recommended
- B) Two nodes and two edges (one conditional from model_step, one from tool_step back to model_step)
- C) Three nodes (start, model_step, tool_step) with routing
- D) Other (please describe)

**Why A:** Standard agentic loop: model decides → (if tools requested AND under limit) → call tools → loop back to model → (if answer OR at limit) → end. LangGraph's `add_conditional_edges` can route to both tool_step and END from model_step, then tool_step always routes back to model_step.

[Answer]: B - Use two nodes with a conditional edge immediately after the model node and an unconditional edge from the tool node back to the model node. The model node increments the AI call counter. Route to the tool node only when tools are requested and fewer than 4 AI calls have been made; otherwise, end. Change state only inside nodes, never inside edges. Preserve the conversation, counters, steps, tokens, tool results and reply. Start fresh for each message without conversation memory. B. Use two nodes with a conditional edge immediately after the model node and an unconditional edge from the tool node back to the model node. The model node increments the AI call counter. Route to the tool node only when tools are requested and fewer than 4 AI calls have been made; otherwise, end. Change state only inside nodes, never inside edges. Preserve the conversation, counters, steps, tokens, tool results and reply. Start fresh for each message without conversation memory.

---

## Assumptions

1. **Employee IDs are always E followed by exactly 3 digits** (based on employees.csv)
2. **The guard should check the entire message text** for any mention of other employee IDs
3. **The 4-call limit counts only AI (model) calls**, not tool calls (the task says "4 AI calls")
4. **Tool results are accumulated** across all tool calls so handler.py can extract citations
5. **The conversation starts fresh** for each message (no multi-turn history in Module 3b, as noted in rules)
6. **State dictionary must include:** conversation (list of Content objects), reply (str), steps (list), ai_calls (int), tokens (dict), tool_results (list)
