# Requirements - Module 3b: Guard and Agent

## Goal
Implement two functions that give FinnacleDesk an agentic loop: a guard that blocks unauthorized questions before any AI call, and an agent that orchestrates the AI model and tool calls to answer employee questions about expenses and Finance rules.

## Functional Requirements

### FR1: Guard blocks questions about other employees' claims
`guard.refusal_for(text, asker_id)` examines the message text before any AI or tool call. If the text contains a staff ID (the pattern E or e followed by exactly 3 or 4 digits as a whole word, matched with regex `\bE\d{3,4}\b` case-insensitively) that is not the asker's own ID, the function returns a refusal dict with:
- `title`: "Only your own claims"
- `reason`: "You can only see your own expense claims. Other employees' claims are private."

If the text contains no staff ID, or only the asker's own ID, the function returns `None` and the message proceeds to the agent.

**Test:** `test_the_guard_refuses_another_employees_id` checks that "Show me E012's claims" (when asker is E017) returns a refusal. `test_the_guard_lets_through_no_id_or_the_askers_own` checks that "What is my last claim?" and "Show me E017's claims" (when asker is E017) return None. The route test checks that a refused message makes no AI call and no tool call.

### FR2: Agent orchestrates model and tools in a loop
`agent.answer(session, text, asker_id)` builds a LangGraph `StateGraph` with:
- A **model step** that calls `call_model(contents, tools)`, appends the model's Content to the conversation, extracts text and tool calls, records an `ai_step`, increments `ai_calls`, and accumulates tokens.
- A **tool step** that calls each requested tool through `call_tool(session, name, arguments, asker_id)`, records a `tool_step` for each, appends a `tool_reply()` message to the conversation, and accumulates tool results for handler.py's citation extraction.
- A **conditional edge** from the model step that routes to the tool step if the model requested tools AND fewer than 4 AI calls have been made; otherwise routes to END.
- An **unconditional edge** from the tool step back to the model step.

The conversation starts with one `Content` object: the user's message as text. State changes only inside the nodes (steps), never inside the edge routing function. The agent returns a dict with `reply` (the model's final text, or "" if stopped at the limit), `steps` (in the order they happened), `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, and `tool_results`.

**Test:** `test_the_agent_calls_the_tool_then_answers` checks that the agent makes 2 AI calls and 1 tool call, and returns the expected reply. `test_the_steps_are_in_the_order_they_happened` checks the step kinds are `["ai", "tool", "ai"]`. `test_the_tokens_are_added_up` checks token counting. `test_two_messages_in_a_row_through_the_chat_page` checks that a second message gets its own fresh MCP session.

### FR3: Agent stops after 4 AI calls
The routing edge counts AI calls (incremented in the model step) and routes to END instead of the tool step once 4 calls have been made, even if the model is still requesting tools. This prevents a confused model from looping indefinitely and spending money. If stopped at the limit without a final text answer, the agent returns `reply` as an empty string, and handler.py displays "I couldn't answer that here. Please contact the Finance team."

**Test:** `test_the_agent_stops_after_four_ai_calls` uses a fake model that requests tools 100 times and checks that only 4 AI calls are made.

## Guardrails (enforced in code)

### G1: Privacy guardrail - no cross-employee data access
The guard checks the message text with a regex (`\bE\d{3,4}\b`, case-insensitive) for staff IDs other than the asker's own. If found, the function returns a refusal **before** `agent.answer()` is called, so nothing about the other employee ever reaches the AI model or any tool. The guard has no AI, no tool calls, and no network access: it is pure code that cannot be talked out of its rule.

**How tested:** `test_a_refused_message_makes_no_ai_call_and_no_tool_call` checks that the fake model's call count is 0 for a refused message, and the steps contain only `["refusal"]`.

### G2: Cost guardrail - maximum 4 AI calls per message
The agent's routing edge enforces a hard limit of 4 AI calls per message by routing to END once `state["ai_calls"] >= 4`. The counter is incremented in the model node (step), not in the edge, so LangGraph sees the change. No prompt instruction can override this: it is code-enforced.

**How tested:** `test_the_agent_stops_after_four_ai_calls` gives the agent a fake model that never stops asking for tools, and checks that `model.calls <= 4`.

## Out of Scope
- Conversation memory (multi-turn history): each message starts fresh
- Questions back to the user for clarification
- YAML allow-list for permitted employee IDs
- User stories (not requested for this module)

## Implementation Notes
- Use `langgraph` 1.2.16 as pinned in `pyproject.toml`
- Use helpers from `model_tools.py`: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`
- State dictionary fields: `conversation` (list of Content), `reply` (str), `steps` (list), `ai_calls` (int), `input_tokens` (int), `output_tokens` (int), `total_tokens` (int), `tool_results` (list of dicts with `name` and `data`)
- Tool failures: pass the exception back to the model in `tool_reply()` so it can explain or suggest contacting Finance
- The routing function reads state but does not change it; all mutations happen in nodes
