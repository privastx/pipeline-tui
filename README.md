# pipeline-tui

Terminal UI for Pipeline CRM with LLM-powered Q&A.

![Screenshot](docs/screenshots/screenshot.png)

![Screenshot1](docs/screenshots/screenshot1.png)

![Screenshot2](docs/screenshots/screenshot2.png)

## Features

- **Command-driven interface** — type commands or ask natural language questions
- **LLM tool calling** — ask questions like "What is my pipeline value?" and the AI queries your CRM data
- **8 built-in tools** — search accounts, list opportunities, get dashboard stats, and more
- **Textual TUI** — responsive terminal interface with input, output log, and footer

## Architecture

```
┌──────────────────────────────────────┐
│  Pipeline (Next.js + PostgreSQL)     │
│  Exposes REST API                    │
└──────────────────┬───────────────────┘
                   │ HTTP
                   ▼
┌──────────────────────────────────────┐
│  pipeline-tui (Python + Textual)     │
│ │
│  ┌──────────┐    ┌────────────────┐  │
│  │ Textual  │───▶│ API Client     │  │
│  │ TUI      │◀───│ (httpx)        │  │
│  └──────────┘    └────────────────┘  │
│                    │                  │
│              ┌─────┴─────┐           │
│              │  Tools    │           │
│              │ (LangChain│           │
│              │  @tool)   │           │
│              └─────┬─────┘           │
│                    │                  │
└────────────────────┼──────────────────┘
                     │ HTTP
                     ▼
┌──────────────────────────────────────┐
│  OpenAI-compatible LLM endpoint      │
│  (any compatible provider)           │
└──────────────────────────────────────┘
```

The TUI is a Python consumer of two HTTP services:
- **CRM API** — data (accounts, contacts, opportunities, activities)
- **LLM endpoint** — inference (OpenAI-compatible API)

## Installation

```bash
# Clone and enter the project
cd pipeline-tui

# Copy and edit configuration
cp .env.example .env

# Project Setup
pyenv local 3.12.9
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -e .
```

## Configuration

Edit `.env`:

```env
CRM_API_BASE=http://localhost:3000/api
LLM_ENDPOINT=http://localhost:8000/v1
```

- `CRM_API_BASE` — URL of the CRM REST API
- `LLM_ENDPOINT` — URL of your OpenAI-compatible LLM endpoint

## Usage

```bash
python main.py
```

### Commands

| Command | Description |
|---------|-------------|
| `:help` | Show available commands |
| `:dashboard` | Show pipeline summary |
| `:stats` | Show pipeline statistics |
| `:accounts` | List all accounts |
| `:opportunities` | List all opportunities |
| `:search <query>` | Search accounts by name or industry |
| `:account <id>` | Get a single account by ID |
| `:opp <id>` | Get a single opportunity by ID |
| `:activities <id>` | Get activities for an opportunity |
| `:contacts <id>` | List contacts for an account |

### Natural Language Questions

Type any question and the AI will use tools to find the answer:

```
> What is my pipeline value?
> Show me deals in proposal stage
> What are the recent activities?
> Which accounts are in the enterprise industry?
```

## Available Tools

| Tool | Description |
|------|-------------|
| `search_accounts(query)` | Search accounts by name or industry |
| `get_account(account_id)` | Get a single account by ID |
| `list_accounts(limit)` | List all accounts |
| `list_opportunities(stage)` | List opportunities, optionally filtered by stage |
| `get_opportunity(opportunity_id)` | Get a single opportunity by ID |
| `get_activities(opportunity_id)` | Get activities for an opportunity |
| `get_dashboard_stats()` | Get pipeline summary (value, stages, counts) |
| `list_contacts(account_id)` | List contacts for an account |

## Project Structure

```
pipeline-tui/
├── pyproject.toml        # Dependencies
├── .env.example          # Configuration template
├── config.py             # Environment configuration
├── models.py             # Pydantic data models
├── api/
│   ├── __init__.py
│   └── client.py         # Async HTTP client for CRM API
├── tools.py              # LangChain tool wrappers
├── agent.py              # LLM setup + tool calling loop
├── tui/
│   ├── __init__.py
│   └── app.py            # Textual TUI application
└── main.py               # Entry point
```

## Tool Calling Flow

1. User types a question
2. LLM receives the question + tool definitions
3. LLM decides which tool to call and with what arguments
4. TUI executes the tool (HTTP call to CRM API)
5. Result is fed back to the LLM
6. LLM synthesizes a natural language answer
7. Answer is displayed in the TUI

Max 5 iterations per question to prevent infinite loops.

## Future

- LangGraph agent for multi-step reasoning
- More interactive TUI with tables, forms, and navigation
- Activity creation and editing from the TUI
