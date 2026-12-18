# Natural-Language Deadline Organizer

An LLM agent that turns deadlines written in everyday words, like "Submit the report Friday afternoon," into saved tasks with real dates. If a date is unclear, or the user sounds unsure ("maybe Wednesday"), it asks instead of guessing.

The model (qwen3:8b, running locally with Ollama) chooses a tool and copies the user's date words. Python calculates the date, saves the task in `tasks.json`, and reads the file again to verify it.

Final project · Student ID ending 51288

## What's new in the final project

- **Certainty check:** before saving, Python checks the user's own message for unsure words. Two versions: a word list, and a separate LLM call that answers SURE or UNSURE. Switch with `CHECK_MODE` in `tools.py` (default: `"llm"`).
- **Number dates:** `dates.py` now understands dates like `3/25/2027`. If a date can be read two ways (`3/12` = 12 March or 3 December), the agent asks.
- **Times without am/pm:** a time like `6:00` now makes the agent ask morning or evening.
- **Evaluation scripts:** two experiments with fixed test sets and expected answers.

## Requirements

- Python 3.9 or newer
- [Ollama](https://ollama.com), with the model downloaded:
  ```
  ollama pull qwen3:8b
  ```
- The `requests` package:
  ```
  pip3 install requests
  ```

## Run the agent

Make sure Ollama is open, then in this folder:

```
python3 agent.py
```

Type a deadline in your own words. Two special commands:

- `file` shows `tasks.json` straight from disk, without the model
- `quit` stops the agent and saves the session to `trace.txt`

Example messages to try:

```
Prepare slides for the group meeting maybe wednesday at 3pm
yes, Wednesday at 3pm
Gym booking 3/12/2027 6:00 pm
Dentist 3/25/2027 9am
What are my next deadlines?
file
quit
```

## Quick tests (no model needed)

```
python3 dates.py     # runs the date checker on fixed phrases
python3 tools.py     # tests the validator, tools and word list
```

## Reproduce the experiments

**Experiment 1: old vs new date checker** (29 phrases, no model needed). `dates_old.py` is the mini-project version of `dates.py`, copied from the `main` branch before the final project was merged.

```
python3 eval_dates.py
```

Results are saved to `eval_dates_results.csv`.

**Experiment 2: word list vs LLM check** (20 messages, LLM run 3 times each, Ollama must be open):

```
python3 eval_certainty.py
```

Results are saved to `eval_certainty_results.csv`.

| Experiment | Old / word list | New / LLM check |
|---|---|---|
| 1. Date checker, 29 phrases | 13 correct, 4 wrong saves | 29 correct, 0 wrong saves |
| 2. Unsure dates, 20 messages | 14/20 correct, 4 missed | 51/60 correct, 0 missed |

The full analysis is in the PDF report.

## Files

| File | What it does |
|---|---|
| `agent.py` | The agent loop: model call, checks, evidence check, trace |
| `tools.py` | Tool definitions, system prompt, validator, executor, certainty check |
| `dates.py` | Turns date words into a real date, or explains why it can't |
| `storage.py` | Saves and loads `tasks.json` |
| `llm_client.py` | Sends requests to Ollama |
| `eval_dates.py` | Experiment 1 |
| `eval_certainty.py` | Experiment 2 |
| `dates_old.py` | Mini-project date checker, used by Experiment 1 |
| `eval_*_results.csv` | Saved experiment results |
| `trace.txt` | Saved test sessions, used as evidence in the report |
