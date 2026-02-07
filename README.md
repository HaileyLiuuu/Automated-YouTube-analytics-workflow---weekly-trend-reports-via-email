# WAT Framework Project

This project uses the **WAT framework** (Workflows, Agents, Tools) for reliable AI-powered automation.

## Architecture

**Layer 1: Workflows** - Markdown SOPs in [`workflows/`](workflows/)
Define objectives, inputs, tools to use, outputs, and edge cases.

**Layer 2: Agents** - AI decision-maker
Reads workflows, orchestrates tools, handles failures, asks clarifying questions.

**Layer 3: Tools** - Python scripts in [`tools/`](tools/)
Deterministic execution: API calls, data transformations, file operations.

## Setup

1. **Copy environment template:**
   ```bash
   cp .env.example .env
   ```

2. **Add your API keys to `.env`:**
   Edit `.env` and add your actual API keys and credentials.

3. **Install Python dependencies** (as needed):
   ```bash
   pip install -r requirements.txt
   ```

4. **Google OAuth setup** (if using Google services):
   - Place your `credentials.json` in the root directory
   - Run authentication to generate `token.json`

## Directory Structure

```
.tmp/              # Temporary files (regenerated as needed)
tools/             # Python scripts for execution
workflows/         # Markdown workflow definitions
.env               # API keys (DO NOT COMMIT)
credentials.json   # Google OAuth (DO NOT COMMIT)
token.json         # Google OAuth token (DO NOT COMMIT)
```

## Usage

1. **Create or select a workflow** in [`workflows/`](workflows/)
2. **Run the AI agent** with the workflow
3. **Agent reads the workflow**, executes tools, delivers results
4. **Outputs go to cloud services** (Google Sheets, Slides, etc.)

## Self-Improvement Loop

When failures occur:
1. Identify what broke
2. Fix the tool
3. Verify the fix
4. Update the workflow
5. Move forward stronger

See [CLAUDE.md](CLAUDE.md) for complete agent instructions.
