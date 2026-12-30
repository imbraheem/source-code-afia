# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this repo is

A teaching case for the SOURCE CODE course: the appointment-booking code of Afia, a fictional NGO with clinics in Iraq (`Asia/Baghdad`) and Bangladesh (`Asia/Dhaka`). The modules in `clinics/` were written by an AI agent and only lightly reviewed. Passing tests and the "Team review" quotes in the docstrings are not evidence that the code is correct.

The user is probably a course participant, so explain your reasoning and leave the decisions the exercise asks for (specs, review judgements, acceptance criteria) to them. If you notice a bug outside the current task, mention it but do not fix it: the course rule is one task, one spec, one small change.

## Commands

```
python -m pytest -v                                               # all tests
python -m pytest tests/test_booking.py -v                         # one file
python -m pytest tests/test_booking.py::test_book_a_free_slot -v  # one test
ruff check .                                                      # lint
bandit -r clinics -q                                              # security patterns
```

The local virtual environment is `.venv` (on Windows: `.venv\Scripts\python -m pytest -v`).

CI (`.github/workflows/ci.yml`) runs these checks on Python 3.12, plus `pip-audit`, Gitleaks and CodeQL. Ruff targets Python 3.11 syntax.


## Limits

- Do not add additional libraries
- Ask before changing any file outside the folder of the workplace