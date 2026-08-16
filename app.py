import os
import streamlit as st
from dotenv import load_dotenv
from agent import graph

MAX_STEPS = 3

load_dotenv()

# Check Streamlit Cloud secrets first, fall back to local .env
api_key = st.secrets.get("ANTHROPIC_API_KEY") or os.getenv("ANTHROPIC_API_KEY")

# Page configuration
st.set_page_config(page_title="Agent Interface", page_icon="🤖", layout="wide")

# Session state initialization
if "output_text" not in st.session_state:
    st.session_state["output_text"] = ""


def run_agent(user_input: str) -> str:
    """Invokes the LangGraph agent and returns the final answer or error."""
    result = graph.invoke(
        {"user_query": user_input, "steps": 0},
        config={"recursion_limit": MAX_STEPS},
    )
    return result.get("answer", "No answer returned.")


def main():
    st.title("🤖 Welcome to Agent Interface!")
    st.subheader("Your personal AI assistant for research and writing")
    st.divider()

    # User Input Form
    with st.form(key="user_view", clear_on_submit=False):
        user_input = st.text_input(
            label="Enter your prompt: ",
            placeholder="e.g., 'Latest AI news this week' or 'Draft a LinkedIn post on data analytics'",
        )
        submit = st.form_submit_button("Run Agent", type="primary")

    # Processing & Thinking Indicator
    if submit:
        with st.spinner("🧠 Agent is thinking and processing your request..."):
            answer = run_agent(user_input)
            st.session_state["output_text"] = answer

    # Display Output Area
    st.markdown("### Output")
    st.text_area(
        label="Response / Feedback:",
        value=st.session_state["output_text"],
        height=250,
        help="Shows the final agent output or validation message.",
    )


if __name__ == "__main__":
    main()
