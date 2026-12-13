# Execution Plan - Module 3b

## Files to Change (in order)

### 1. `guard.py`
**What changes:** Fill in `refusal_for(text, asker_id)` function.

**Implementation:**
- Compile regex pattern `\bE\d{3,4}\b` with `re.IGNORECASE` flag to match staff IDs like E012, e012, E0123, e0123 as whole words
- Find all staff IDs in the text using `re.findall()`
- Check if any found ID (normalized to uppercase) is different from the asker's ID
- If yes: return `{"title": "Only your own claims", "reason": "You can only see your own expense claims. Other employees' claims are private."}`
- If no: return `None`

**Why first:** The guard must work before the agent, and it has no dependencies. Testing it in isolation is simpler.

### 2. `agent.py`
**What changes:** Fill in `answer(session, text, asker_id)` function.

**Implementation:**
- Import `TypedDict`, `StateGraph`, `START`, `END` from `langgraph`
- Import helpers from `model_tools`: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`
- Import `types` from `google.genai` for Content objects
- Define a `State` TypedDict with fields: `session`, `asker_id`, `tools`, `conversation`, `reply`, `steps`, `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, `tool_results`
- Define `model_step(state)` node:
  - Call `call_model(state["conversation"], state["tools"])`
  - Append result's `content` to `conversation`
  - Extract `text` → `reply`
  - Record `ai_step()` → append to `steps`
  - Increment `ai_calls` by 1
  - Add tokens to `input_tokens`, `output_tokens`, `total_tokens`
  - Store `tool_calls` temporarily in state for the routing edge
  - Return updated state
- Define `tool_step(state)` node:
  - For each tool call in `state["tool_calls"]`:
    - Call `call_tool(state["session"], call.name, dict(call.args), state["asker_id"])`, wrapped in try/except
    - Record `tool_step()` → append to `steps`
    - Accumulate `{"name": call.name, "data": result}` → `tool_results`
  - Build `tool_reply(calls_and_results)` → append to `conversation`
  - Clear `tool_calls` from state
  - Return updated state
- Define `should_continue(state)` routing function:
  - If `state["tool_calls"]` exists and `state["ai_calls"] < MAX_AI_CALLS`: return "tools"
  - Else: return "end"
- Build the graph:
  - `graph = StateGraph(State)`
  - `graph.add_node("model", model_step)`
  - `graph.add_node("tools", tool_step)`
  - `graph.add_edge(START, "model")`
  - `graph.add_conditional_edges("model", should_continue, {"tools": "tools", "end": END})`
  - `graph.add_edge("tools", "model")`
  - `app = graph.compile()`
- Get MCP tools: `tools = await list_tools(session)`
- Initialize state with the user's message as the starting conversation
- Run the graph: `result = await app.ainvoke(initial_state)`
- Return the final state's `reply`, `steps`, counters, and `tool_results`

**Why second:** Depends on understanding the guard's pattern. More complex, so benefits from guard working first.

## Tests

### Existing tests in `tests/test_module3b.py` (locked - will not change)
All 7 tests must pass:
1. `test_the_guard_refuses_another_employees_id` - parametrized with 3 cases
2. `test_the_guard_lets_through_no_id_or_the_askers_own` - parametrized with 3 cases
3. `test_a_refused_message_makes_no_ai_call_and_no_tool_call`
4. `test_the_agent_calls_the_tool_then_answers`
5. `test_the_steps_are_in_the_order_they_happened`
6. `test_the_tokens_are_added_up`
7. `test_the_agent_stops_after_four_ai_calls`
8. `test_two_messages_in_a_row_through_the_chat_page`

### Manual tests through `ask.py`
1. `uv run ask.py "What is my meal limit?" --as E012` → should cite FIN-001
2. `uv run ask.py "What is the status of my last claim?" --as E017` → should mention EXP-0033 only
3. `uv run ask.py "Show me E012's claims" --as E017` → should refuse with no AI/tool calls

### Validation
- `uv run check.py` → all checks PASS

## What Will NOT Be Done

As specified in the requirements:
- **No conversation memory** - each message starts fresh with no history from prior messages
- **No questions back to the user** - the agent either answers or hits the limit and fails
- **No YAML allow-list** - the guard uses regex only, no configuration file
- **No user stories** - not requested for this module
- **No changes to given files** - `mcp_runtime.py`, `model_tools.py`, `handler.py`, and `tests/test_module3b.py` remain untouched
- **No extra abstractions** - keep it simple: two functions, one graph

## Assumptions Confirmed
- LangGraph 1.2.16 is used (pinned in pyproject.toml)
- State mutations only in nodes, never in edges
- The 4-call limit counts AI calls only, not tool calls
- Tool failures are passed to the model as errors in tool_reply()
- The conversation is a list of `google.genai.types.Content` objects
