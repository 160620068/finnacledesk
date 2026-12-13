# Code Generation Plan - Module 3b

## Part 1: Implement the Guard (`guard.py`)

- [x] **Step 1.1:** Import `re` module at the top of `guard.py`
- [x] **Step 1.2:** Compile the staff ID regex pattern `\bE\d{3,4}\b` with `re.IGNORECASE` flag as a module-level constant
- [x] **Step 1.3:** Implement `refusal_for(text, asker_id)` function:
  - Use `re.findall()` to extract all staff IDs from the text
  - Normalize found IDs and asker_id to uppercase for comparison
  - Check if any found ID differs from the asker's ID
  - Return the specified refusal dict or None as appropriate
- [x] **Step 1.4:** Test guard in isolation with `pytest tests/test_module3b.py::test_the_guard_refuses_another_employees_id`
- [x] **Step 1.5:** Test guard allows own ID with `pytest tests/test_module3b.py::test_the_guard_lets_through_no_id_or_the_askers_own`

## Part 2: Implement the Agent (`agent.py`)

- [x] **Step 2.1:** Add imports at the top of `agent.py`:
  - `import time` for timing tool calls
  - `from typing import TypedDict, Any` for type hints
  - `from langgraph.graph import StateGraph, START, END` for the graph
  - `from google.genai import types` for Content objects
  - `from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step`
  - Keep existing `MAX_AI_CALLS = 4` constant

- [x] **Step 2.2:** Define the `State` TypedDict with all required fields:
  - `session`: ClientSession
  - `asker_id`: str
  - `tools`: list[dict]
  - `conversation`: list (of Content objects)
  - `reply`: str
  - `steps`: list[dict]
  - `ai_calls`: int
  - `input_tokens`: int
  - `output_tokens`: int
  - `total_tokens`: int
  - `tool_results`: list[dict]
  - `tool_calls`: list (temporary storage for routing)

- [x] **Step 2.3:** Implement `model_step(state: State) -> State` function:
  - Call `call_model(state["conversation"], state["tools"])` and await the result
  - Append the returned `content` to `state["conversation"]`
  - Store the returned `text` in `state["reply"]`
  - Create an `ai_step()` dict and append to `state["steps"]`
  - Increment `state["ai_calls"]` by 1
  - Add `usage_metadata` tokens to the state's token counters
  - Store `tool_calls` in `state["tool_calls"]` for routing
  - Return the updated state dict

- [x] **Step 2.4:** Implement `tool_step(state: State) -> State` function:
  - Initialize an empty list `calls_and_results`
  - For each tool call in `state["tool_calls"]`:
    - Record start time with `time.time()`
    - Try to call `call_tool(state["session"], call.name, dict(call.args), state["asker_id"])` with await
    - Catch exceptions and store them as the result
    - Record end time and calculate duration
    - Create a `tool_step()` dict and append to `state["steps"]`
    - Append `{"name": call.name, "data": result}` to `state["tool_results"]`
    - Append `(call, result)` to `calls_and_results`
  - Create `tool_reply(calls_and_results)` and append to `state["conversation"]`
  - Clear `state["tool_calls"]` (set to empty list)
  - Return the updated state dict

- [x] **Step 2.5:** Implement `should_continue(state: State) -> str` routing function:
  - Check if `state.get("tool_calls")` exists and is non-empty
  - Check if `state["ai_calls"] < MAX_AI_CALLS`
  - Return `"tools"` if both conditions are true, otherwise return `"end"`
  - Do NOT modify state in this function

- [x] **Step 2.6:** Implement the main `answer(session, text, asker_id)` async function:
  - Get MCP tools: `tools = await list_tools(session)`
  - Create the StateGraph: `graph = StateGraph(State)`
  - Add nodes: `graph.add_node("model", model_step)` and `graph.add_node("tools", tool_step)`
  - Add edge from START to model: `graph.add_edge(START, "model")`
  - Add conditional edges from model: `graph.add_conditional_edges("model", should_continue, {"tools": "tools", "end": END})`
  - Add edge from tools back to model: `graph.add_edge("tools", "model")`
  - Compile the graph: `app = graph.compile()`
  - Initialize state with user's message as a Content object
  - Invoke the graph: `final_state = await app.ainvoke(initial_state)`
  - Extract and return the required fields from final_state

## Part 3: Testing

- [x] **Step 3.1:** Run all unit tests: `uv run pytest tests/test_module3b.py -v`
- [x] **Step 3.2:** Test manual case 1: `uv run ask.py "What is my meal limit?" --as E012` (should cite FIN-001)
- [x] **Step 3.3:** Test manual case 2: `uv run ask.py "What is the status of my last claim?" --as E017` (should mention EXP-0033)
- [x] **Step 3.4:** Test manual case 3: `uv run ask.py "Show me E012's claims" --as E017` (should refuse with no AI/tool calls)
- [x] **Step 3.5:** Run validation: `uv run check.py` (all checks must PASS)

## Part 4: Final Verification

- [x] **Step 4.1:** Verify no changes to given files (mcp_runtime.py, model_tools.py, handler.py, tests/test_module3b.py)
- [x] **Step 4.2:** Confirm all 8 test cases pass
- [x] **Step 4.3:** Confirm all 3 manual ask.py tests produce correct output
- [x] **Step 4.4:** Confirm check.py shows all PASS
- [x] **Step 4.5:** Write test report with quoted output from each test run
