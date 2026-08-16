# Multi-Agent Research & Writing Interface (LangGraph + Claude + Streamlit)

A specialized multi-agent workflow that dynamically classifies user prompts, routes tasks to dedicated specialist agents (Researcher vs. Writer), and delivers structured responses through an interactive Streamlit UI. 

The project includes one tool:

- **Web Search** — fetches recent web snippets using DuckDuckGo (no API key required).

You can see and test the live app [here](https://agent-interface.streamlit.app/).

---

## The Problem

General LLM prompts often fail when mixing unstructured creative drafting with real-time factual research. A single monolithic prompt tends to hallucinate facts or produce overly generic prose. This project isolates prompt validation, web search synthesis, and content refinement into discrete graph nodes.

---

## Architecture Diagram

```
           ┌──────────────────────┐
           │        START         │
           └──────────┬───────────┘
                      │
                      ▼
           ┌──────────────────────┐
           │   supervisor_agent   │ (Validates input & bounds)
           └──────────┬───────────┘
                      │
                      ▼
               [ routing_logic ]
                /            \
               /              \
              ▼                ▼
 ┌──────────────────┐    ┌──────────────────┐
 │ researcher_agent │    │   writer_agent   │
 │  (DDGS Search)   │    │ (Content Draft)  │
 └─────────┬────────┘    └────────┬─────────┘
           │                      │
           └──────────┬───────────┘
                      ▼
           ┌──────────────────────┐
           │         END          │
           └──────────────────────┘
```

---

## Node Breakdown

| Node                   | Responsibilities                                                                       |
| ---------------------- | -------------------------------------------------------------------------------------- |
| **`supervisor_agent`** | Validates prompt integrity (character bounds, non-blank checks) and initializes state. |
| **`routing_logic`**    | Conditional router that inspects intent to select the appropriate specialist agent.    |
| **`researcher_agent`** | Executes live DuckDuckGo web searches with timeout guards and summarizes findings.     |
| **`writer_agent`**     | Refines, structures, and polishes unstructured input into clean prose.                 |

---

## Tradeoffs & Design Decisions

- **Specialist Routing vs. Single Generalist Agent:** Rather than equipping one agent with all tools (which increases token usage and tool hallucination risk), routing splits tasks between single-purpose agents.
- **Synchronous UI vs. Webhooks:** Used Streamlit session state for rapid local testing and immediate visual feedback instead of building a decoupled background worker queue.
- **DuckDuckGo vs. Paid SERP APIs:** Chose `duckduckgo-search` to keep the project completely free and local without managing third-party search credentials.

---

## What I'd Do Differently / Next Improvements

- **Streaming Token Output:** Implement token streaming directly into Streamlit containers so users see partial responses as Claude generates them.
- **Persistent Checkpointing:** Swap in-memory state for PostgreSQL or SQLite checkpointing to allow cross-session conversation persistence.
- **Dynamic Multi-Step Plan:** Allow the supervisor to chain _both_ the researcher and writer sequentially (search first, then write) rather than routing to only one.

---

## Related Projects

- [CLI Raw Python Agent](https://github.com/SuryaPrakash-24/cli-agentic-search-assistant) — The foundational ReAct loop written by hand.
- [RAG Search Assistant](https://github.com/SuryaPrakash-24/rag-based-search-assistant) — Vector store retrieval using ChromaDB.

---

## Tech stack

| Layer                  | Technology                              |
| ---------------------- | --------------------------------------- |
| **Frontend UI**        | Streamlit                               |
| **Orchestration**      | LangGraph                               |
| **LLM Engine**         | Anthropic Claude Haiku 4.5              |
| **Search Integration** | DuckDuckGo Search (`duckduckgo-search`) |

---

## Project structure

```text
agent-interface/
│
├── agent.py          # State definition, routing, and specialist nodes
├── tools.py          # Web search tool wrapper
├── app.py            # Streamlit web interface & execution runner
├── requirements.txt
├── .gitignore
└── README.md

```

---

## Getting started

### Prerequisites

- Python 3.10+

Needs to be updated!

### 1. Clone the repository

```bash
git clone https://github.com/SuryaPrakash-24/agent-interface.git
cd agent-interface
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Set your Claude API key

Sign up on [platform.claude.com](https://platform.claude.com/), if not done already, and generate a new API key.

**Linux / macOS**

```bash
export ANTHROPIC_API_KEY="your_api_key_here"
```

**Windows (PowerShell)**

```powershell
setx ANTHROPIC_API_KEY "your_api_key_here"
```

Restart the terminal after setting the variable.

### 4. Run the code

```bash
streamlit run app.py
```

---

## Demo

https://github.com/user-attachments/assets/6b504163-eb9d-40f7-9ac4-c39ed88dfffc


---

## License

MIT
