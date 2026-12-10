# CNA Writing Grader Linux 1.0.0 — Setup

The grader opens Chromium through Playwright and scans pending CNA writing
activities. Install it from source on Linux. At startup, select local Ollama,
remote Ollama, or Google Gemini's free-tier API. The browser and AI provider are
not included in the source files.

## Requirements

- Python 3.11 or newer
- Tkinter, venv support, and pip
- Playwright's Chromium browser and its Linux shared libraries
- One grading provider:
  - Ollama running on this computer
  - Ollama reachable on a private network
  - A Google AI Studio API key for Gemini

## Install

On Debian/Kali/Ubuntu, install the system packages:

```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip python3-tk
```

Open a terminal in the project folder, then create and activate a virtual
environment. Install Playwright from the project's pip requirements and install
its Chromium browser:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m playwright install chromium
```

If Chromium reports missing shared libraries, install the browser dependencies:

```bash
.venv/bin/python -m playwright install-deps chromium
```

Always run the project with its virtual-environment Python (`.venv/bin/python`)
or activate `.venv` first. Avoid the distro-provided `python3-playwright`
package; the pip-installed Playwright package in the virtual environment includes
the driver it needs.

## Select A Grader

Start the program:

```bash
source .venv/bin/activate
python grade_cna.py
```

Choose one of the displayed providers:

- **Local Ollama**: install Ollama and a model locally. The default model is
  `qwen2.5:3b`; if it is missing, the grader tries another installed model.
- **Remote Ollama**: enter the reachable server URL when prompted. Use a private
  network such as Tailscale, and do not expose an unauthenticated Ollama server
  to the public internet. You may set `CNA_REMOTE_OLLAMA_URL` to skip the URL
  prompt.
- **Google Gemini free tier**: create a key at
  [Google AI Studio API keys](https://aistudio.google.com/apikey). The key is
  requested at startup if `GEMINI_API_KEY` or `GOOGLE_API_KEY` is not set.
  Requests send the assignment and student response to Google. Free-tier terms
  may allow submitted prompts to be used to improve Google's products; review
  Google's current terms and your school's student-data policies before using it.

`CNA_GRADING_MODEL` selects the Ollama model. For example:

```bash
export CNA_GRADING_MODEL="llama3.2:3b"
python grade_cna.py
```

## Review And Submission

After selecting a grader, choose whether to automatically submit all AI-suggested
grades. Automatic submission defaults to off. When it remains off, review each
assignment, student response, proposed grade, and feedback. Press `y` to submit,
`n` to grade manually in the browser, or `s` to skip. You can also press `a` on
an individual suggestion to submit it and automatically submit the remaining
suggestions for that run.

AI suggestions can be wrong. Use automatic submission only when you are
comfortable letting the grader submit without per-activity confirmation.
