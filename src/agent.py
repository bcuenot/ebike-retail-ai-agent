
"""Configure and initialize the e-bike customer care agent.

Loads the OpenRouter model configuration and system prompt,
registers the LangChain tools, and sets up conversation memory
and Pydantic structured output.
"""

from langchain_openrouter import ChatOpenRouter
from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver
from langchain.agents.structured_output import ToolStrategy
from datetime import datetime
from zoneinfo import ZoneInfo

from src.config import OPENROUTER_API_KEY, OPENROUTER_MODEL
from src.schemas import AgentResponse
from src.system_prompt import SYSTEM_PROMPT as SYSTEM_PROMPT_TEMPLATE
from src.tools import inventory_search, product_detail, stock_live_check, order_lookup, workshop_search, repair_cost_lookup
from src.data_loader import load_json

bikes = load_json("bikes.json")
categories = sorted({bike["category"] for bike in bikes if bike.get("status") == "active"})
categories_text = ", ".join(categories)
current_date = datetime.now(ZoneInfo("Europe/Paris")).date().isoformat()
SYSTEM_PROMPT = SYSTEM_PROMPT_TEMPLATE.format(current_date=current_date, categories_text=categories_text)

llm = ChatOpenRouter(
    model=OPENROUTER_MODEL,
    api_key=OPENROUTER_API_KEY,
    temperature=0,
    request_timeout=60000,
    max_retries=0
)

memory = InMemorySaver()
agent = create_agent(
    model=llm,
    tools=[inventory_search, product_detail, stock_live_check, order_lookup, workshop_search, repair_cost_lookup],
    system_prompt=SYSTEM_PROMPT,
    checkpointer=memory,
    response_format=ToolStrategy(AgentResponse)
)

