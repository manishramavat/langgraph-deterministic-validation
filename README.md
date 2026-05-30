# Deterministic Validation for LLM Structured Output

Companion code for the article **"Stop Asking LLMs to Verify Themselves."**

Reflection — adding a second LLM call to "critique" the first — doesn't work
reliably for structured output. The same model that made the error has the same
blind spots when reviewing it, and its worst failure mode is *confidently
approving wrong output*.

The fix is to separate **error detection** (give it to a deterministic
validator) from **error correction** (give it to the LLM, with exact errors fed
back):

```
Generate → Validate with a real validator → Feed exact errors back → Retry
```

## Files

| File | What it does |
| --- | --- |
| `schema.py` | The JSON Schema for a deployment config. |
| `validator.py` | Schema validation **plus** cross-field business rules. This is your source of truth. |
| `agent.py` | The LangGraph loop: generate → validate → (retry \| done). |
| `test_validator.py` | Tests proving the validator catches each failure mode. |

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export OPENAI_API_KEY=sk-...
```

## Run

```bash
python agent.py          # runs the full generate→validate→retry loop
pytest                   # runs the validator tests (no API key needed)
```

The validator and its tests run without any API key — only `agent.py` calls the
LLM.

## The core idea

LLMs are excellent at *fixing* errors when you tell them exactly what's wrong.
They're terrible at *finding* their own errors. So:

- The validator catches everything (it's deterministic, runs in microseconds,
  never hallucinates a passing result).
- The LLM fixes everything the validator catches (the feedback is unambiguous).

If the loop can't produce a valid config within `MAX_ATTEMPTS`, it stops and
escalates rather than burning tokens — the residual errors are usually ambiguity
in your spec, not a fixable generation problem.

## When to use this

Can you write a function that returns `true`/`false` for your agent's output?

- **Yes** → wire it into a generate → validate → retry loop (JSON Schema, `EXPLAIN`
  for SQL, a compiler for code, `terraform validate`, etc.).
- **No** (correctness is subjective, like tone or persuasiveness) → reflection or
  human review is appropriate.
