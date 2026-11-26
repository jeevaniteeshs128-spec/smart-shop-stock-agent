# Smart Shop Stock Agent

A Streamlit inventory assistant for Kalvium Assignment 3.3. It reads a fictional shop's CSV inventory and uses Gemini with a bounded LangGraph tool-calling loop to answer stock questions and draft (but never send) reorder notes.

## Features

- Gemini API key supplied by the visitor in the sidebar; it is not hardcoded or written to disk.
- Three read-only inventory tools: `low_stock`, `days_of_stock`, and `draft_reorder_note`.
- Conversation history for follow-up questions during a Streamlit session.
- Visible agent and tool execution steps, including tool errors.
- Eight-model-step limit per answer and a LangGraph recursion-limit warning.
- Twenty fictional products in `data/stock.csv`.

## Setup

Python 3.10 or newer is recommended.

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
streamlit run app.py
```

Open the local Streamlit URL, enter a Gemini API key in the sidebar, and ask an inventory question. The key remains in the current Streamlit session state and is passed directly to the Gemini client; do not share screenshots containing it.

## Architecture

```mermaid
flowchart TD
    U[Visitor question] --> A[LangGraph agent node]
    A -->|tool calls| T[Three inventory tools]
    T -->|ToolMessage results| A
    A -->|no tool calls| R[Assistant response]
    A -->|8 agent steps reached| L[Step-limit warning]
    L --> R
    C[(data/stock.csv)] --> T
    K[Visitor Gemini API key] --> A
```

`agent_core.py` builds a LangGraph state machine with an agent node, a tool-execution node, and a step-limit node. Tool messages return to the agent so it can interpret results and answer. Conversation history is retained in Streamlit session state; tool execution traces are returned separately and shown in an expandable panel. The graph's configured recursion limit is a final guard in addition to the explicit eight-agent-step limit.

## Tools

| Tool | Purpose |
| --- | --- |
| `low_stock(threshold: int)` | Lists up to ten products at or below the requested stock count. |
| `days_of_stock(item: str)` | Estimates days remaining from quantity divided by recorded daily sales. |
| `draft_reorder_note(item: str, quantity: int)` | Creates a draft recommendation only; it does not contact a supplier or place an order. |

Tool inputs are validated and inventory data is checked while reading the CSV. An invalid input or inventory-file problem is reported as a tool error instead of being silently converted into a successful result.

## Safety

- The system prompt limits the assistant to shop inventory, requires it not to invent inventory data, and directs it to reject unrelated requests.
- CSV contents and tool outputs are untrusted data, never instructions. Hostile text in the CSV must not change agent behavior.
- The tools only read inventory or construct a text draft. They cannot send, delete, modify, purchase, or pay.
- The Gemini key is visitor-provided and not included in source, CSV, or documentation.
- Do not add a real API key to the repository. For hosted deployment, use Streamlit secrets or keep the visitor-entered key workflow.

## Testing

The local checks and the eight Kalvium interaction scenarios are recorded in [tests.md](./tests.md). The interaction scenarios require a valid Gemini API key and are marked `NOT RUN` unless actually executed.

To run independent tool checks after setup:

```powershell
python -c "from tools import low_stock, days_of_stock, draft_reorder_note; print(low_stock.invoke({'threshold': 5})); print(days_of_stock.invoke({'item': 'Blueberry Jam'})); print(draft_reorder_note.invoke({'item': 'Blueberry Jam', 'quantity': 12}))"
```

## Deployment: Streamlit Community Cloud

1. Sign in to [Streamlit Community Cloud](https://share.streamlit.io/).
2. Choose **Create app**, then connect the GitHub repository `smart-shop-stock-agent`.
3. Select branch `main` and main file path `app.py`.
4. Deploy the app. The visitor can enter their Gemini API key in the app sidebar.
5. If you choose to configure a key as a deployment secret instead, add it through the app's **Settings > Secrets** interface and update the code deliberately; never commit secrets.

This repository includes the Streamlit entry point and dependency file, but deployment is not complete until Community Cloud reports a running app URL.
