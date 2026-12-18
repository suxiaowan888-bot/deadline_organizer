# Natural-Language Deadline Organizer

Mini project by [XIAOWAN SU] (Student ID ending 51288)

## The problem

People write deadlines in everyday language, like "Submit the report Friday
afternoon." This agent turns sentences like that into saved deadlines, lists
upcoming deadlines, and **asks the user instead of inventing a date** when the
date is missing or unclear.

## How it works

A local language model (qwen3:8b through Ollama) decides what to do. It can
choose between three tools. Python checks every choice before anything runs,
and every result goes back to the model so it can decide the next step.

```mermaid
flowchart TD
    U[User message] --> M[Model chooses a tool or replies]
    M -->|tool call| V{Parser and validator}
    V -->|rejected| O[Error sent back to the model]
    V -->|allowed| E[Executor: dates.py and storage.py]
    E --> R[Result sent back to the model]
    O --> M
    R --> M
    M -->|ask_user| Q[Question shown to the user]
    M -->|text reply| C{Claims a save that did not happen?}
    C -->|yes| F[CHECK FAILED sent back to the model]
    F --> M
    C -->|no| D[Reply shown, then EVIDENCE check of tasks.json]
```

| Tool | When the model uses it |
|---|---|
| `add_task(title, date_phrase)` | The user gives a task with a date |
| `list_tasks(limit)` | The user asks about deadlines |
| `ask_user(question)` | The date is missing or unclear |

### Python checks (the model cannot skip these)

- **Dates are calculated by Python, not the model.** `dates.py` returns `ok`,
  `unclear`, `missing`, or `past`. Only `ok` dates are saved.
- **No invented dates.** The date words must appear in the user's own messages.
- **Saves are verified.** After saving, Python reads `tasks.json` again.
- **False claims are blocked.** If the model says a task was saved when
  nothing was saved, the reply is not shown, and the model is told to correct it.
- **Step budget.** The loop stops after `MAX_STEPS` (6) steps.
- **Evidence line.** After every message, Python counts the tasks on disk.

## Files

| File | Purpose |
|---|---|
| `agent.py` | The agent loop. **Run this file.** |
| `llm_client.py` | Sends messages to Ollama |
| `tools.py` | Tool menu, system prompt, parser, validator, executor |
| `dates.py` | Turns date words into a date, or explains why it can't |
| `storage.py` | Saves and loads tasks in `tasks.json` |
| `process_log.txt` | Every test, problem, and fix, in order |
| `trace.txt` | Full record of agent runs (decisions, tool calls, results) |
| `screenshots/` | Screenshots of the demo and problem cases |

## Requirements

- macOS or Windows
- Python 3.9 or newer
- [Ollama](https://ollama.com) with the `qwen3:8b` model
- The `requests` package

## Setup

1. Install Ollama and open it.
2. Download the model:
   ```
   ollama pull qwen3:8b
   ```
3. Install the Python package:
   ```
   python3 -m pip install -r requirements.txt
   ```
   (On Windows, use `python` instead of `python3`.)

## How to run

```
python3 agent.py
```

Type a message after `YOU:`. Two extra commands:

- `file` shows `tasks.json` straight from disk, without the model
- `quit` stops the program and saves the trace to `trace.txt`

`tasks.json` is created automatically the first time a task is saved.

### Demo script

Type one message at a time:

```
Submit the report Friday afternoon.
Prepare slides for the group meeting sometime next week.
Wednesday at 3pm
What are my next deadlines?
file
quit
```

## Testing each part

Each file can be run on its own to test it:

| Command | What it tests |
|---|---|
| `python3 llm_client.py` | The model replies |
| `python3 dates.py` | 11 date phrases with a fixed "now" |
| `python3 storage.py` | Saving and loading (adds a "Test task") |
| `python3 tools.py` | Validator and executor with hand-written proposals |

Note: `storage.py` and `tools.py` add test tasks. Delete `tasks.json` afterward.

## Problem cases tested

| Case | Result |
|---|---|
| Vague date ("sometime next week") | Not saved; the agent asked for a date |
| Two possible dates ("next Friday") | Python returned both options; the agent asked which one |
| Date in the past ("yesterday") | Not saved; the agent asked for a new date |
| Model falsely claimed a save | Caught by the evidence check, then blocked by a new check |
| Ollama closed | Clear error; the agent recovered after Ollama reopened |
| Damaged `tasks.json` | File not overwritten; the agent reported the problem |

Details are in `process_log.txt` and `trace.txt`.

## Known limitations

- "maybe Wednesday at 3pm" is saved as a firm deadline; words like "maybe"
  are not treated as unclear yet.
- The agent does not always mention assumptions (for example, 23:59 when no
  time is given), even though the tool reports them.
- `dates.py` supports common formats only (for example, not "11/20" or
  "in a week").
- The false-claim check looks for set phrases, so unusual wording may be missed.

## Note

On macOS with Python 3.9, a `NotOpenSSLWarning` may appear. It is harmless.