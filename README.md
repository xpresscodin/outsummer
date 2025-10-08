# Outsummer

Outsummer is a command line and extensible Python package that retrieves Outlook email conversations within a date range, summarizes the back-and-forth in helpdesk-friendly language, and optionally creates Kayako tickets. The design keeps growth in mind: connectors are isolated, summarizers are pluggable, and configuration is handled with environment variables.

## Features

- **Date range filtering** – Pull Outlook messages using Microsoft Graph for any interval.
- **Structured summaries** – Each ticket summary starts with "The customer reported…" and "The customer was advised…", references ID numbers when available, and adds Notes for lengthy threads.
- **LLM ready** – Use deterministic summaries for testing or plug into OpenAI by providing an API key.
- **Ticket automation** – Optionally create Kayako tickets with the generated summaries.
- **Extensible architecture** – Swap connectors, extend formatting rules, or bolt on new outputs without changing the core service.

## Installation

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .[dev]
```

## Configuration

Create a `.env` file or export environment variables:

```
MICROSOFT_TOKEN="<graph-token>"
KAYAKO_BASE_URL="https://yourkayako/api/v1"
KAYAKO_API_KEY="<kayako-key>"
KAYAKO_API_SECRET="<kayako-secret>"
OPENAI_API_KEY="<openai-key>"
HELPDESK_DOMAIN="@helpdesk"
```

OpenAI settings are optional. Without them the rule-based summarizer is used.

## Usage

Summarize Outlook messages between two dates and print them to the terminal:

```bash
outsummer summarize --start 2025-05-01 --end 2025-05-30
```

Write the summaries to a file and create tickets in Kayako:

```bash
outsummer summarize \
  --start 2025-05-01 \
  --end 2025-05-30 \
  --output summaries.md \
  --create-tickets \
  --use-openai
```

The CLI output numbers each summary, includes the conversation date, and respects the helpdesk phrasing standards.

## Building a Windows executable

If you want a double-clickable application for a helpdesk workstation, you can
bundle the CLI into a standalone Windows executable with PyInstaller. Perform
the build on a Windows 10/11 PC that has Python 3.10 or later installed:

```powershell
py -m pip install .[packaging]
py scripts/build_windows_exe.py
```

The command writes `Outsummer.exe` to the `dist` directory. Copy the executable
and a `.env` file that contains your credentials (same keys shown in the
configuration section) into the folder where you plan to run the tool. When the
executable launches, it loads the environment variables from the current
working directory, so the `.env` can sit beside `Outsummer.exe`.

You can still pass the usual CLI flags:

```powershell
Outsummer.exe summarize --start 2025-05-01 --end 2025-05-30 --output May.md
```

To refresh the binary after making code changes, rerun the build script with
`--clean`. Add `--no-onefile` if you prefer PyInstaller's folder-based output
instead of a single executable.

## Testing

Run the tests with coverage:

```bash
pytest --cov
```

## Next steps

- Implement OAuth token refresh for Microsoft Graph.
- Persist summaries and ticket IDs to a datastore for auditing.
- Add a lightweight UI or browser extension using the same service layer.

