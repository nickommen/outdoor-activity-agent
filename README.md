# National Park Trip Planning Assistant

A LangChain-powered AI agent that helps you plan national park trips by searching for parks, checking alerts, and providing weather forecasts.

## Features

- **National Park Search**: Find parks by state code and activity keywords (hiking, camping, etc.)
- **Safety Alerts**: Check active closures, hazards, and cautions for specific parks
- **Weather Forecasting**: Get 7-day forecasts with temperature, precipitation, and wind data
- **Intelligent Recommendations**: Agent reasons across park availability, safety alerts, and weather conditions

## Tools

The agent has access to three specialized tools:

1. **search_national_parks** - Search NPS parks by state and activity keyword
2. **get_park_alerts** - Retrieve active alerts for a specific park using its park code
3. **get_weather_forecast** - Fetch weather forecast for given coordinates via Open-Meteo

## APIs Used

- **National Park Service API** (https://developer.nps.gov) - Requires free API key
- **Open-Meteo Forecast API** (https://api.open-meteo.com) - No API key required

## Installation

### Prerequisites

- Python 3.10 or higher
- Anthropic API key (from https://console.anthropic.com)
- National Park Service API key (from https://developer.nps.gov)

### Setup

#### Option 1: Using `uv` (Recommended)

**Benefits**: Faster dependency resolution, automatic virtual environment management, and better reproducibility.

1. Install `uv` if you haven't already:
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

2. Clone and navigate to the repository:
```bash
cd /path/to/outdoor-activity-agent
```

3. Install dependencies with `uv`:
```bash
uv sync
```

4. Create a `.env` file in the project root:
```bash
ANTHROPIC_API_KEY=your-anthropic-api-key-here
NPS_API_KEY=your-nps-api-key-here
```

5. Run the agent:
```bash
uv run python main.py
```

#### Option 2: Using Traditional pip

1. Clone and navigate to the repository:
```bash
cd /path/to/outdoor-activity-agent
```

2. Create and activate a virtual environment:
```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

3. Install the project and dependencies:
```bash
pip install -e .
```

4. Create a `.env` file in the project root:
```bash
ANTHROPIC_API_KEY=your-anthropic-api-key-here
NPS_API_KEY=your-nps-api-key-here
```

5. Run the agent:
```bash
python main.py
```

## Usage

### Run the Agent

With `uv`:
```bash
uv run python main.py
```

With traditional Python:
```bash
python main.py
```

The agent will run with the first example query by default. To try different queries, edit the `EXAMPLE_QUERIES` list in `main.py`.

### Example Queries

```python
# Find parks by state and activity
"I want to go hiking in Colorado next week. Which national park should I visit and what is the weather forecast?"

# Check specific park
"I'm planning a trip to Rocky Mountain National Park. Are there any closures or alerts? What's the weather looking like?"

# Search by activity
"Find me national parks in California with good hiking trails. Check for any alerts and give me the weather forecast."

# Multiple states
"Which national parks in Utah are good for camping? Check for alerts and weather."
```

### Programmatic Usage

```python
from main import run_agent

query = "I want to visit Acadia National Park in Maine. What's the current status and weather forecast?"
answer = run_agent(query)
print(answer)
```

## Project Structure

```
outdoor-activity-agent/
├── main.py              # Main agent setup and execution (includes system prompt)
├── tools.py             # LangChain tools (refactored from LangFlow)
├── pyproject.toml       # Project metadata and dependencies
├── .env                 # Environment variables (API keys, not committed)
├── .env.temp            # Environment variables template
├── .gitignore           # Git ignore patterns
└── README.md            # This file
```

## How It Works

The agent follows a structured reasoning process:

1. **Search Parks**: When you mention a state, the agent calls `search_national_parks` to find candidate parks
2. **Check Safety**: For each park, it calls `get_park_alerts` to check for closures or hazards
3. **Get Weather**: Using coordinates from park search, it calls `get_weather_forecast` for the travel dates
4. **Recommend**: The agent reasons across all data to recommend the best park with safe conditions

## Tool Details

### search_national_parks

Searches NPS parks by state code and optional activity keyword.

**Parameters:**
- `state_code` (str): Two-letter state code (e.g., 'CO', 'CA', 'NY')
- `query` (str, optional): Activity keyword (e.g., 'hiking', 'camping')
- `limit` (int, optional): Max number of results (default: 5)

**Returns:** JSON with park name, park_code, description, coordinates, states, designation, and URL

### get_park_alerts

Retrieves active hazard and closure alerts for a specific park.

**Parameters:**
- `park_code` (str): Four-letter park code (e.g., 'romo', 'acad', 'grca')

**Returns:** JSON with alert title, category, description, and URL

### get_weather_forecast

Fetches weather forecast from Open-Meteo API.

**Parameters:**
- `latitude` (str): Decimal latitude (e.g., '40.3428')
- `longitude` (str): Decimal longitude (e.g., '-105.6836')
- `forecast_days` (int, optional): Number of days (1-16, default: 7)
- `timezone` (str, optional): Timezone or 'auto' (default: 'auto')

**Returns:** JSON with daily temperature, precipitation, wind, weather codes, sunrise/sunset

## Development

### Dependency Management

This project uses `pyproject.toml` for dependency management, compatible with both `uv` and traditional pip workflows.

**Adding dependencies with `uv`:**
```bash
uv add <package-name>
```

**Adding dependencies with pip:**
```bash
# Activate your virtual environment first
pip install <package-name>
# Then add it to pyproject.toml dependencies list manually
```

**Generating requirements.txt (if needed for deployment):**
```bash
uv pip compile pyproject.toml -o requirements.txt
```

### Refactored from LangFlow

This project was originally built using LangFlow 1.7 Custom Components and has been refactored to pure LangChain. The business logic in the tools remains identical, with only framework-specific changes.

**Changes made:**
- Removed `lfx.*` imports and Component classes
- Added `@tool` decorator to functions
- Converted `Data(data=...)` returns to `json.dumps(...)`
- Updated tool parameter handling from LangFlow inputs to function parameters

### Testing Tools Individually

```python
from tools import search_national_parks, get_park_alerts, get_weather_forecast

# Test park search
result = search_national_parks("CO", query="hiking", limit=3)
print(result)

# Test alerts
result = get_park_alerts("romo")  # Rocky Mountain NP
print(result)

# Test weather
result = get_weather_forecast("40.3428", "-105.6836", forecast_days=7)
print(result)
```

## Common Park Codes

- `romo` - Rocky Mountain National Park
- `grca` - Grand Canyon National Park
- `yell` - Yellowstone National Park
- `acad` - Acadia National Park
- `yose` - Yosemite National Park
- `zion` - Zion National Park
- `grte` - Grand Teton National Park

## Troubleshooting

### Authentication Error (401)

If you see `anthropic.AuthenticationError: Error code: 401`, verify:
- Your Anthropic API key is valid and active
- The `.env` file is in the project root
- The API key is properly formatted with no extra spaces

### NPS API Errors

If park searches fail:
- Check that your NPS API key is valid (get one at https://developer.nps.gov)
- Note: `DEMO_KEY` has rate limits and may not work for production use

### Module Import Errors

If using `uv`:
```bash
uv sync
uv run python main.py
```

If using traditional pip, make sure you're using the virtual environment and have installed the project:
```bash
source .venv/bin/activate
pip install -e .
```

## License

This project is open source and available for educational and personal use.

## Contributing

Contributions welcome! Areas for improvement:
- Add more NPS API endpoints (events, campgrounds, visitor centers)
- Implement caching for API responses
- Add support for date range queries
- Create web UI with Streamlit or Gradio
- Add unit tests for tools

## Acknowledgments

- **LangChain** - Agent framework
- **Anthropic** - Claude AI model
- **National Park Service** - Park data and alerts API
- **Open-Meteo** - Free weather forecast API
