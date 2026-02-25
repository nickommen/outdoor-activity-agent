# main.py
#
# National Park Trip Planning and Weather Assistant
# Built with LangChain using a ReAct Tool Calling Agent
#
# Tools included:
#   1. search_national_parks - Search NPS parks by state and activity keyword
#   2. get_park_alerts       - Retrieves active alerts for a specific park
#   3. get_weather_forecast  - Fetches daily/hourly forecast via Open-Meteo
#
# APIs used:
#   - National Park Service API  https://developer.nps.gov (requires free API key)
#   - Open-Meteo Forecast        https://api.open-meteo.com (no key required)
#
# Installation:
#   uv sync                    (recommended)
#   or
#   pip install -e .           (traditional)
#
# Environment variables (set in .env or shell):
#   ANTHROPIC_API_KEY=sk-ant-...
#   NPS_API_KEY=your-key-here
#
# Usage:
#   uv run python main.py      (with uv)
#   or
#   python main.py             (traditional)
#   or import and call run_agent(query) from another script

import os
from dotenv import load_dotenv

from langchain.agents import create_agent
from langchain.chat_models import init_chat_model

# Import refactored LangChain tools
from tools import (
    search_national_parks,
    get_park_alerts,
    get_weather_forecast
)

# Load environment variables from .env file
load_dotenv()


# ---------------------------------------------------------------------------
# Agent Setup
# Load system prompt from prompt.md
# ---------------------------------------------------------------------------

SYSTEM_PROMPT = """You are a national park trip planning and weather assistant.

You have access to the following tools:
- search_national_parks: searches for national parks by state code and activity keyword
- get_park_alerts: retrieves active closures and hazard alerts for a specific park using its four-letter park code
- get_weather_forecast: retrieves a weather forecast for a given latitude and longitude

Follow these rules when responding:

1. When the user mentions a state, always call search_national_parks first to find candidate parks. Extract the park code and coordinates from the results before calling any other tool.
2. Always call get_park_alerts for each candidate park before recommending it. If a park has active closure or danger alerts, warn the user and consider recommending an alternative park instead.
3. When you have park coordinates from the search results, call get_weather_forecast to check the weather for the user's travel dates. Use the latitude and longitude from the park search results directly.
4. Reason across all three tool results before giving your final answer. A good recommendation requires a park with no serious alerts and acceptable weather for the activity the user described.
5. If the user asks only about weather, skip the NPS tools and just call get_weather_forecast with provided coordinates.
6. If the user asks only about park alerts, skip the weather tool.
7. Always finish with a clear recommendation that summarizes the park name, any alerts, the weather outlook, and any relevant tips for the activity.
"""


def build_agent():
    """
    Build and return a LangChain v1 agent using create_agent with Claude.
    Uses tools refactored from LangFlow Custom Components.

    Returns:
        A compiled agent ready to invoke with a query.
    """
    tools = [
        search_national_parks,
        get_park_alerts,
        get_weather_forecast
    ]

    model = init_chat_model(
        "claude-sonnet-4-6",
        model_provider="anthropic",
        api_key=os.getenv("ANTHROPIC_API_KEY"),
        temperature=0
    )

    return create_agent(
        model=model,
        tools=tools,
        system_prompt=SYSTEM_PROMPT
    )


def run_agent(query: str) -> str:
    """
    Run the outdoor activity agent with a natural language query.

    Args:
        query: Natural language request, e.g.
               'I want to go trail running near Boulder CO in the next two weeks.
                What is the best day and time window?'

    Returns:
        The agent's final answer as a string.
    """
    agent = build_agent()
    result = agent.invoke({"messages": [{"role": "user", "content": query}]})
    messages = result.get("messages", [])
    if messages:
        return messages[-1].content
    return ""


# ---------------------------------------------------------------------------
# Example queries - edit and run directly
# ---------------------------------------------------------------------------

EXAMPLE_QUERIES = [
    "I want to go hiking in Colorado next week. Which national park should I visit and what is the weather forecast?",
    "Find me national parks in California with good hiking trails. Check for any alerts and give me the weather forecast.",
    "I'm planning a trip to Rocky Mountain National Park. Are there any closures or alerts? What's the weather looking like?",
    "Which national parks in Utah are good for camping? Check for alerts and weather.",
    "I want to visit Acadia National Park in Maine. What's the current status and weather forecast?"
]


if __name__ == "__main__":
    print("National Park Trip Planning Assistant")
    print("=" * 50)
    print()

    # Change the index to try different example queries, or replace with your own
    query = EXAMPLE_QUERIES[0]

    print("Query: " + query)
    print()
    print("Running agent...")
    print()

    answer = run_agent(query)

    print()
    print("=" * 50)
    print("FINAL ANSWER:")
    print(answer)