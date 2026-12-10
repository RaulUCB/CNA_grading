# CNA Writing Grader — Linux 1.0.0

A teacher tool for reviewing CNA writing activities and suggesting grades and
short feedback. It requires an English response; answers in another language are
suggested as `Incorrect`. English grammar mistakes alone do not make an otherwise
understandable, relevant answer incorrect.

This is the Linux source release. It adds Linux setup and runtime selection for
local Ollama, remote Ollama, or Google Gemini's free-tier API. Gemini sends
prompts and student responses to Google; its free-tier terms may allow submitted
prompts to be used to improve Google products. A Google AI Studio API key is
required for Gemini.

The existing Windows standalone release remains separate at
[Windows v1.1.0](https://github.com/RaulUCB/CNA_grading/releases/tag/v1.1.0).
This Linux release does not replace or update the Windows app.

See [LINUX_SETUP.md](./LINUX_SETUP.md) for Linux installation,
[WINDOWS_SETUP.md](./WINDOWS_SETUP.md) for Windows setup and build instructions,
and [CHANGELOG.md](./CHANGELOG.md) for the separate Linux and Windows release
histories.

## Linux Installation

Install and launch from the project folder:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m playwright install chromium
python grade_cna.py
```

To select a specific installed Ollama model:

```bash
export CNA_GRADING_MODEL="llama3.2:3b"
python grade_cna.py
```

At startup, choose a grading backend and whether to automatically submit every
AI suggestion. Automatic submission is off by default. If left off, the app scans
classes for pending writing activities, displays each assignment, student
response, proposed grade, and feedback, then waits for your choice:

- `y`: submit this suggestion
- `a`: submit this suggestion and automatically submit every remaining suggestion
  during this run
- `n`: grade manually in the browser
- `s`: skip without submitting

See [WINDOWS_SETUP.md](./WINDOWS_SETUP.md) for the unchanged Windows standalone
application and build instructions.

## Review and safety

AI suggestions can be wrong. Check the assignment, response, grade, and feedback
before submitting. Startup auto-submit and `a` disable per-activity confirmation;
use either only when you are comfortable allowing automatic submission.
Credentials are requested at runtime and should not be added to source files.
