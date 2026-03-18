# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is the **OhMyOpenCode Agent Config Manager** - a Flask web application that provides a GUI for managing AI agent model configurations used by the oh-my-opencode system. The app reads, analyzes, and writes JSON configuration files that map AI agents to specific LLM models.

## Development Commands

### Running the Application
```bash
python app.py
```
The Flask app runs on port 5555 in debug mode.

### Dependency Management
The project uses uv for dependency management:
```bash
# Install dependencies
uv pip install -e .

# Update dependencies
uv lock
```

### Testing Model Discovery
```bash
opencode models
```
This CLI command discovers available models from the opencode system.

## Architecture

### Core Components

**Single-File Flask Application** (`app.py`):
- Web server on port 5555 with REST API endpoints
- JSON config file handling with support for `//` comments
- Live model discovery via the `opencode` CLI tool
- GitHub API integration to fetch model requirements
- LLM integration for intelligent config analysis

**Configuration File Structure**:
The app manages `~/.config/opencode/oh-my-opencode.json` which contains:
- `agents`: Named AI agents with their assigned models (e.g., `sisyphus`, `atlas`, `prometheus`)
- `categories`: Task categories with model preferences (e.g., `visual-engineering`, `ultrabrain`, `deep`)

**Data Flow**:
1. Config file read → JSON parsed (comments stripped) → API endpoint returns structure
2. User updates model → POST to save endpoint → Config file rewritten
3. Model discovery → `opencode models` CLI → Parsed for provider/model format
4. AI analysis → Fetch TS file from GitHub → Parse structure → Call LLM → Apply recommendations

### Key Functions

**Configuration Handling**:
- `read_config()`: Reads and parses JSON with comment support
- `write_config()`: Writes config back (comments are lost)
- `_strip_json_comments()`: Removes `//` comments while preserving string content

**Model Discovery**:
- `get_available_models()`: Runs `opencode models` and parses output for `provider/model` format

**External Integration**:
- `fetch_model_requirements_ts()`: Fetches TypeScript model definitions from GitHub
- `parse_model_requirements_ts()`: Complex regex parsing to extract agent/category model requirements
- `call_llm()`: OpenAI-compatible API calls with custom base_url support

### API Endpoints

- `GET /api/config`: Returns current configuration
- `POST /api/config`: Saves full configuration
- `POST /api/config/agent`: Updates individual agent model
- `POST /api/config/category`: Updates individual category model
- `GET /api/models`: Returns available models from opencode CLI
- `GET /api/model-requirements`: Fetches and parses model requirements from GitHub
- `POST /api/llm-analyze`: Uses LLM to analyze model requirements
- `POST /api/apply-recommendations`: Applies LLM-generated recommendations

## Important Implementation Details

### TypeScript Parsing Complexity
The `parse_model_requirements_ts()` function handles complex TypeScript nested objects and uses brace counting to extract fallback chains. It must handle both quoted and unquoted keys, nested structures, and variant fields.

### Comment Handling
The config file supports `//` comments, but they are lost when the config is rewritten. The `_strip_json_comments()` function preserves comments inside string literals while removing genuine comments.

### Model Matching
When applying LLM recommendations, the system attempts fuzzy matching between recommended models and available models using substring matching on both provider and model name components.

### Windows Compatibility
The app uses `shell=True` for subprocess calls, which is necessary on Windows for `opencode` command discovery.

## Configuration File Location

The app manages the user's oh-my-opencode configuration at:
```
~/.config/opencode/oh-my-opencode.json
```

This path is defined in `CONFIG_PATH` at the top of app.py. The file contains AI agent and category definitions with their model assignments, temperatures, and variants.

## Agent/Category Types

The config system manages two main entity types:

**Agents**: Named AI assistants with specific roles (e.g., `sisyphus` for orchestration, `oracle` for architecture review)

**Categories**: Task types with model preferences (e.g., `deep` for long tasks, `quick` for fast operations)

Both support optional fields: `model`, `temperature`, and `variant`.
