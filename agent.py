"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict, Any

from google.genai import types
from langgraph.graph import StateGraph, START, END
from mcp import ClientSession

from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step as make_tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class State(TypedDict):
    """State passed through the graph nodes."""
    session: ClientSession
    asker_id: str
    tools: list[dict]
    conversation: list[types.Content]
    reply: str
    steps: list[dict]
    ai_calls: int
    input_tokens: int
    output_tokens: int
    total_tokens: int
    tool_results: list[dict]
    tool_calls: list  # Temporary storage for routing


async def model_step(state: State) -> State:
    """Call the AI model with the current conversation and tools."""
    result = await call_model(state["conversation"], state["tools"])
    
    # Append model's content to conversation
    state["conversation"].append(result["content"])
    
    # Store the reply text
    state["reply"] = result["text"]
    
    # Record this AI call in steps
    state["steps"].append(ai_step(state["ai_calls"] + 1, result))
    
    # Increment AI call counter
    state["ai_calls"] += 1
    
    # Accumulate tokens
    usage = result["usage_metadata"]
    state["input_tokens"] += usage["input_tokens"]
    state["output_tokens"] += usage["output_tokens"]
    state["total_tokens"] += usage["total_tokens"]
    
    # Store tool calls for routing
    state["tool_calls"] = result["tool_calls"]
    
    return state


async def tools_node(state: State) -> State:
    """Execute the requested tools and add results to conversation."""
    calls_and_results = []
    
    for call in state["tool_calls"]:
        start = time.time()
        
        # Call the tool and handle errors
        try:
            result = await call_tool(state["session"], call.name, dict(call.args), state["asker_id"])
        except Exception as e:
            result = e
        
        seconds = round(time.time() - start, 2)
        
        # Record the tool call in steps
        state["steps"].append(make_tool_step(call.name, result, seconds))
        
        # Store for handler.py's citation extraction
        state["tool_results"].append({"name": call.name, "data": result})
        
        # Store for tool_reply
        calls_and_results.append((call, result))
    
    # Add tool results to conversation
    state["conversation"].append(tool_reply(calls_and_results))
    
    # Clear tool calls
    state["tool_calls"] = []
    
    return state


def should_continue(state: State) -> str:
    """Route to tools if requested and under limit, otherwise end."""
    has_tool_calls = bool(state.get("tool_calls"))
    under_limit = state["ai_calls"] < MAX_AI_CALLS
    
    if has_tool_calls and under_limit:
        return "tools"
    return "end"


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    # Get available tools from MCP server
    tools = await list_tools(session)
    
    # Build the graph
    graph = StateGraph(State)
    graph.add_node("model", model_step)
    graph.add_node("tools", tools_node)
    
    # Add edges
    graph.add_edge(START, "model")
    graph.add_conditional_edges("model", should_continue, {"tools": "tools", "end": END})
    graph.add_edge("tools", "model")
    
    # Compile the graph
    app = graph.compile()
    
    # Initialize state with user's message
    initial_state: State = {
        "session": session,
        "asker_id": asker_id,
        "tools": tools,
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "reply": "",
        "steps": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
        "tool_calls": [],
    }
    
    # Run the graph
    final_state = await app.ainvoke(initial_state)
    
    # Return the required fields
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
