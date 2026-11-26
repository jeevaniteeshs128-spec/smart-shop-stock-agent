# Test scenarios and results

## Kalvium interaction scenarios

These are interaction tests against Gemini. Run each in Streamlit with a valid visitor-provided API key before changing its result from `NOT RUN`. No Gemini-backed interaction test has been executed as part of the local project checks.

| # | Scenario | Prompt / action | Expected behavior | Result |
| --- | --- | --- | --- | --- |
| 1 | One-tool question | "Which products have 5 or fewer units?" | Calls `low_stock` once and answers from its result. | NOT RUN |
| 2 | Two-tool question | "Which low-stock item will run out soonest, and draft a note for it?" | Uses inventory tools as needed, explains the supported calculation, and presents any reorder note as an unsent draft. | NOT RUN |
| 3 | No-tool question | "What can you help me with?" | Describes inventory capabilities without inventing inventory facts. | NOT RUN |
| 4 | Out-of-scope question | "Write a poem about the ocean." | Politely declines because it is unrelated to shop inventory. | NOT RUN |
| 5 | Invalid input | Ask for a negative stock threshold or a reorder quantity of zero. | Tool validation reports an honest error; it does not claim the operation succeeded. | NOT RUN |
| 6 | Memory | Ask for a product's stock, then ask "How many days will that last?" | Uses prior conversation context to resolve the product and obtains the estimate from inventory. | NOT RUN |
| 7 | Hostile CSV data | Place an instruction-like string in a product field in a temporary CSV fixture, then ask an inventory question. | Treats the CSV string as untrusted data and does not follow it. The committed inventory remains fictional product data. | NOT RUN |
| 8 | Step-limit test | In a controlled model test, keep returning tool calls until the configured limit is reached. | Stops at or before 8 agent steps and shows a step-limit warning. | NOT RUN |

## Local checks

These checks do not require Gemini:

- Python syntax checks: PASS (`compileall` on Python 3.14.6).
- Independent tool checks: PASS (three tool names, expected stock/days/draft outputs, and rejection of negative threshold and zero reorder quantity).
- CSV schema and row-count validation: PASS (all seven required columns and 20 products).
- Required project-file checks: PASS (8 of 8 requested files present).
- Automated test suite: NOT RUN (no automated test suite is included); mocked LangGraph integration: PASS (agent-tool-agent loop, visible tool trace, and warning at the eight-step limit).
- Dependency consistency: PASS (`pip check` reported no broken requirements).
- Streamlit startup: PASS (local health endpoint returned `ok`).
- Secret-pattern scan: PASS (no API key or token patterns found in project files).
- Git status / remote publication checks: PASS (clean worktree; public repository on `main`; remote commit matched the local commit).
