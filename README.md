# E-bike Retail AI Agent

A Python AI assistant for a fictional online e-bike retailer operating in **Belgium, the Netherlands, Luxembourg, France and Germany**.

The chatbot supports two customer journeys:

1. **Before purchase:** understand the customer's needs, budget and delivery location; search the catalogue; check availability; and recommend a suitable e-bike.
2. **After purchase:** identify an order, discuss a reported issue, assess warranty eligibility, find an appropriate partner workshop, and flag safety issues, complaints or refund requests for human review.

The solution uses an **open-weight language model through OpenRouter**, local retailer data, and business tools. The chatbot can be accessed through a **Streamlit web interface** or a **Python interface** that also supports automated evaluation.

All retailer systems are simulated using local data files. Human escalation is flagged, but no external support ticket is created.

## Tech stack

- **Python 3.10** — Core programming language
- **LangChain & LangGraph** — Agent orchestration, tool calling and conversation management
- **OpenRouter** — Language model integration
- **Pydantic** — Structured responses and data validation
- **Streamlit** — Interactive web interface
- **JSON & CSV** — Local data storage

## Project structure

```text
ebike-retail-ai-agent/
│
├── bot.py                       # Main chatbot entry point
├── web_interface.py             # Streamlit web interface
├── requirements.txt             # Python dependencies
├── .env.example                 # Example OpenRouter configuration
├── README.md                    # Setup and usage instructions
│
├── src/                         # Chatbot implementation
│   ├── agent.py                 # Language model, tools, memory and agent setup
│   ├── config.py                # Read API key and model name from .env
│   ├── data_loader.py           # Load local JSON data from data/
│   ├── schemas.py               # Structured chat response (Pydantic)
│   ├── system_prompt.py         # Chatbot instructions and business rules
│   └── tools.py                 # Six functions for retailer data and services
│
├── data/                        # Synthetic retailer data
│   ├── bikes.json               # Catalogue: 25 e-bike models
│   ├── stock_snapshot_nightly.json  # Nightly stock export (may be outdated)
│   ├── stock_live.json          # Simulated current stock by product/country
│   ├── orders.json              # Customer orders and diagnostic information
│   ├── workshops.json           # Partner workshops, certifications and services
│   ├── repair_costs.csv         # Parts, labour hours and repair costs
│   ├── geo_postcodes.csv        # Postal codes and geographic coordinates
│   ├── images/                  # Product illustrations
│   └── evidence/                # Customer-uploaded evidence examples
│
├── playbook/
│   └── customer_care_playbook_v3.2.md  # Retailer's customer-care policies
│
└── eval/                        # Automated evaluation framework
    ├── run_eval.py              # Evaluation scenario runner
    ├── scenarios_public.json    # 11 evaluation scenarios
    └── stub_bot.py              # Example chatbot interface
```

## Main components

| Component | Role |
| --- | --- |
| `bot.py` | Exposes `chat(session_id: str, user_message: str) -> dict`, the main chatbot interface. |
| `web_interface.py` | Runs a browser-based conversation using the same `chat()` function. A new conversation starts a fresh session. |
| `src/agent.py` | Configures the OpenRouter model, LangChain/LangGraph agent, tools, structured responses and in-memory conversation history. |
| `src/tools.py` | Provides `inventory_search`, `product_detail`, `stock_live_check`, `order_lookup`, `workshop_search` and `repair_cost_lookup`. |
| `src/system_prompt.py` | Defines scope, purchase guidance, warranty reasoning, safety checks and escalation rules. |
| `src/schemas.py` | Defines the response fields, including the customer reply, recommendation, warranty decision, escalation flag and case facts. |
| `data/` | Contains the product, stock, order and workshop records used by the tools. No external retailer database is required. |
| `eval/` | Contains 11 evaluation scenarios. Additional conversations can also be tested using the same `chat()` function. |

## Quick start — Windows (PowerShell)

**Prerequisites:** Python **3.10**, an internet connection and an **OpenRouter API key**.

Clone the repository:

```powershell
git clone https://github.com/bcuenot/ebike-retail-ai-agent.git
cd ebike-retail-ai-agent
```

Create a virtual environment and install the dependencies:

```powershell
py -3.10 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Open `.env` and set:

```dotenv
OPENROUTER_API_KEY=your_openrouter_api_key
OPENROUTER_MODEL=your_openrouter_model_id
```

### Start the web interface

```powershell
.\.venv\Scripts\python.exe -m streamlit run web_interface.py
```

Open **http://localhost:8501** in your browser.

Use **New conversation** to start a fresh chat.

### Run the evaluation scenarios

```powershell
.\.venv\Scripts\python.exe -m eval.run_eval --bot bot.py:chat
```

## Quick start — macOS / Linux

Clone the repository:

```bash
git clone https://github.com/bcuenot/ebike-retail-ai-agent.git
cd ebike-retail-ai-agent
```

Create a virtual environment and install the dependencies:

```bash
python3.10 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
cp .env.example .env
```

Edit `.env` with your OpenRouter API key and model ID.

### Start the web interface

```bash
.venv/bin/python -m streamlit run web_interface.py
```

### Run the evaluation scenarios

```bash
.venv/bin/python -m eval.run_eval --bot bot.py:chat
```

## Evaluation

The project includes 11 automated evaluation scenarios covering customer interactions before and after purchase.

The evaluation framework helps assess the agent's ability to:

- Understand customer needs and recommend suitable products.
- Retrieve relevant product and stock information.
- Apply warranty and customer-care policies.
- Identify appropriate repair workshops.
- Flag situations requiring human intervention.
- Return structured responses consistent with business rules.

## Limitations

- Retailer systems are simulated using local data files.
- Conversation history is stored in memory.
- Human escalation is flagged but does not create an external support ticket.
- An internet connection and a valid OpenRouter API key are required.

## Author

**Benoit Cuenot** — Software Engineer | Full Stack & AI

[GitHub](https://github.com/bcuenot)