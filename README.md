# E-bike Retail Chatbot — Sia Business Case

A Python AI assistant for a fictional online e-bike retailer operating in **Belgium, the Netherlands, Luxembourg, France and Germany**.

The chatbot supports two customer journeys:

1. **Before purchase:** understand the customer's needs, budget and delivery location; search the catalogue; check availability; and recommend a suitable e-bike.
2. **After purchase:** identify an order, discuss a reported issue, assess warranty eligibility, find an appropriate partner workshop, and flag safety issues, complaints or refund requests for human review.

The solution uses an **open-weight language model through OpenRouter**, local retailer data, and business tools. The same chatbot can be accessed through a **Streamlit web interface** or the **Python function required by Sia's evaluation runner**. All retailer systems are simulated with the supplied local files; human escalation is flagged, but no external support ticket is created.

## Project structure

```text
ebike-chatbot/
│
├── bot.py                       # chat(session_id, user_message): Sia evaluation entry point
├── web_interface.py             # Streamlit web chat and New conversation button
├── requirements.txt             # Python packages, including Streamlit
├── .env.example                 # Example OpenRouter configuration (no secret key)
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
├── data/                        # Synthetic data supplied for the case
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
└── eval/                        # Evaluation files supplied by Sia
    ├── run_eval.py              # Official scenario runner
    ├── scenarios_public.json    # 11 public evaluation scenarios
    └── stub_bot.py              # Example of the required chatbot interface
```

### Main components

| Component | Role |
| --- | --- |
| `bot.py` | Exposes `chat(session_id: str, user_message: str) -> dict`, the interface used by the evaluation runner. |
| `web_interface.py` | Runs a browser-based conversation using the **same** `chat()` function. A new conversation starts a fresh session. |
| `src/agent.py` | Configures the OpenRouter model, LangChain/LangGraph agent, tools, structured responses and in-memory conversation history. |
| `src/tools.py` | Provides `inventory_search`, `product_detail`, `stock_live_check`, `order_lookup`, `workshop_search` and `repair_cost_lookup`. |
| `src/system_prompt.py` | Defines scope, purchase guidance, warranty reasoning, safety checks and escalation rules. |
| `src/schemas.py` | Defines the response fields, including the customer reply, recommendation, warranty decision, escalation flag and case facts. |
| `data/` | Contains the product, stock, order and workshop records used by the tools. No external retailer database is required. |
| `eval/` | Contains Sia's public tests; additional conversations can also be tested using the same `chat()` function. |

## Quick start — Windows (PowerShell)

**Prerequisites:** Python **3.10** installed, an internet connection, and an **OpenRouter API key**.

Run these commands from the project root:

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

**Start the web interface:**

```powershell
.\.venv\Scripts\python.exe -m streamlit run web_interface.py
```

Open **http://localhost:8501**. Use **New conversation** to start a fresh chat.

**Run the 11 public evaluation scenarios:**

```powershell
.\.venv\Scripts\python.exe -m eval.run_eval --bot bot.py:chat
```

## macOS / Linux

```bash
python3.10 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
cp .env.example .env
# Edit .env with your API key and model ID.
.venv/bin/python -m streamlit run web_interface.py
# Or run the public evaluation:
.venv/bin/python -m eval.run_eval --bot bot.py:chat
```

