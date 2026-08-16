import os
from typing import Literal
from typing_extensions import TypedDict

from langchain_anthropic import ChatAnthropic
from langgraph.graph import StateGraph, START, END

# from IPython.display import Image, display

from concurrent.futures import ThreadPoolExecutor, TimeoutError

from tools import tools, tools_by_name

MAX_STEPS = 3
TOOL_TIMEOUT = 60


# Initializing the State
class State(TypedDict):
    user_query: str
    answer: str
    steps: int
    valid: bool


llm = ChatAnthropic(model="claude-haiku-4-5", max_tokens=1024)
# model_with_tools = llm.bind_tools(tools)


# Defining a function to validate the user prompt
def validate_prompt(user_input: str) -> str:

    if not isinstance(user_input, str) or user_input.isdigit():
        raise ValueError("Input must be a string.\n")

    user_input = user_input.strip()

    if len(user_input) == 0 or not user_input:
        raise ValueError("Input is blank. Please enter a valid prompt.\n")

    if len(user_input) > 1000:
        raise ValueError("Input exceeds maximum allowed length of 1000 characters.\n")

    return user_input


# Defining an function to add a time-out feature for tool calls
def run_tool_with_timeout(tool_func, timeout_seconds, *args, **kwargs):
    with ThreadPoolExecutor(max_workers=1) as executor:
        future = executor.submit(tool_func, *args, **kwargs)

        try:
            return future.result(timeout=timeout_seconds)
        except TimeoutError:
            return "Error: Tool call timed out."
        except Exception as e:
            return f"Error: Tool call failed: {e}"


# Node Functions
# --- Researcher Agent ---
def researcher_agent(state: State) -> State:
    """
    Executes a ReAct-style agent that processes a user query.

    This function takes the current state (which includes the user's question),
    creates an agent using the Claude model and the `duckduckgo-search` tool,
    then runs the agent to get a response. The final answer is returned as updated state.

    Args:
        state (AgentState): A dictionary with the user's query.

    Returns:
        dict: Updated state with the generated answer.
    """

    print("--- Researcher Node ---")

    search_results = run_tool_with_timeout(
        tools[0].invoke, TOOL_TIMEOUT, {"user_query": state["user_query"]}
    )

    response = llm.invoke(f"""
    Answer the user's question using the search results.

    User question:
    {state["user_query"]}

    Search results:
    {search_results}

    Return only the final answer.
    """)

    return {
        **state,
        "user_query": state["user_query"],
        "answer": response.content.strip(),
        "steps": state["steps"],
    }


# --- Writer Agent ---
def writer_agent(state: State) -> State:
    """
    A writer agent that uses the LLM to process and write a polished paragraph from the user query.

    Args:
        state (AgentState): A dictionary with the user's query.

    Returns:
        dict: Updated state with the generated answer from the LLM.
    """

    print("--- Writer Node ---")

    prompt = f"""
    Process and write a polished paragraph from the input notes. 
    Input: 
    {state['user_query']}

    Return only the final output.
    """

    response = llm.invoke(prompt)

    return {
        **state,
        "user_query": state["user_query"],
        "answer": response.content.strip(),
        "steps": state["steps"],
    }


# --- Supervisor Agent ---
def supervisor_agent(state: State) -> str:
    """
    Captures a user query from the command line and updates the state.

    This function acts as an input node in the LangGraph workflow. It prompts the user
    to enter a query via the console, then stores that input in the shared state under
    the 'user_query' key, which will be used to route to the appropriate agents.

    Args:
        state (AgentState): The current state dictionary (can be empty or partially filled).

    Returns:
        dict: Updated state containing the user's query.
    """
    print("--- Input Node ---")

    try:
        query = validate_prompt(state["user_query"])

        return {**state, "user_query": query, "valid": True}

    except ValueError as e:

        return {**state, "answer": str(e), "valid": False}


agent_docs = {
    "researcher_agent": researcher_agent.__doc__,
    "writer_agent": writer_agent.__doc__,
}


# Creating a routing logic function
def routing_logic(state: State) -> Literal["researcher_agent", "writer_agent"]:
    """
    Uses the LLM to choose between 'researcher_agent' and 'writer_agent'
    based on the intent of the user query and the agents' docstrings.

    Args:
        state (AgentState): The current state containing the user query.

    Returns:
        str: The name of the next node to route to.
    """
    prompt = f"""
    You are a router agent. Your task is to choose the best agent for the job.
    Here is the user query: {state['user_query']}

    You can choose from the following agents:
    - researcher_agent: {agent_docs['researcher_agent']}
    - writer_agent: {agent_docs['writer_agent']}

    Which agent should handle this query? Respond with just the agent name.
    """

    if not state["valid"]:
        return END

    if state["steps"] >= MAX_STEPS:
        print("Reached maximum step limit. Stopping the loop.")
        return END

    state["steps"] += 1
    print(f"Step count: {state["steps"]}")

    response = llm.invoke(prompt)
    decision = response.content.strip().lower()

    if "researcher_agent" in decision:
        return "researcher_agent"

    if "writer_agent" in decision:
        return "writer_agent"

    # Ambiguous input: default rather than crash
    print(
        f"Ambiguous routing decision ('{response.content}'), defaulting to writer_agent"
    )
    return "writer_agent"


# Graph Construction
builder = StateGraph(State)

builder.add_node("supervisor_agent", supervisor_agent)
builder.add_node("researcher_agent", researcher_agent)
builder.add_node("writer_agent", writer_agent)

builder.add_edge(START, "supervisor_agent")
builder.add_conditional_edges(
    "supervisor_agent",
    routing_logic,
    {"researcher_agent": "researcher_agent", "writer_agent": "writer_agent", END: END},
)
builder.add_edge("researcher_agent", END)
builder.add_edge("writer_agent", END)

graph = builder.compile()

# Image(graph.get_graph().draw_mermaid_png())
