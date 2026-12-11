# CNA Writing Grader 1.1.0

A Windows app that visits CNA writing activities and suggests a grade and short
feedback using local Ollama, remote Ollama, or Google Gemini. It requires an English
response; answers in another language are suggested as `Incorrect`. English grammar
mistakes alone do not make an otherwise understandable, relevant answer incorrect.
This is a tool for teachers.

## Run the standalone Windows app

Download and extract `CNAWritingGrader-win-x64.zip`, then run
`CNAWritingGrader.exe` from the extracted folder. The app includes Python and
Playwright's Chromium browser. It does not include an AI service or model. Choose
local Ollama, remote Ollama, or Gemini when prompted in the console; see
[WINDOWS_SETUP.md](./WINDOWS_SETUP.md) for backend setup.

On launch, you can enter additional AI instructions. They are saved locally and
used on future runs, as extra guidance that cannot override the grader's core rules.
Use **Check for updates** to check GitHub for a newer published release. Updates
are downloaded manually from the releases page; the app does not replace itself.

See [WINDOWS_SETUP.md](./WINDOWS_SETUP.md) for setup, building, and update
instructions, and [CHANGELOG.md](./CHANGELOG.md) for release history.

## Run from source

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m playwright install chromium
python .\grade_cna.py
```

To select a specific installed Ollama model for that PowerShell session (the same
setting works when launching the standalone EXE):

```powershell
$env:CNA_GRADING_MODEL = "llama3.2:3b"
python .\grade_cna.py
# Or, when launching the standalone app:
.\CNAWritingGrader.exe
```

The app prompts for CNA credentials in the terminal. It scans classes for pending
writing activities, displays each assignment, student response, proposed grade,
and feedback, then waits for your choice. After clicking **Start grading**, choose
the grading backend in the terminal:

- `1`: Ollama on this computer (`http://localhost:11434` by default)
- `2`: Ollama on a remote computer; enter its server URL when prompted
- `3`: Google Gemini; enter a Google AI Studio API key when prompted

For Ollama, `CNA_GRADING_MODEL` selects the model (default `qwen2.5:3b`).
`CNA_OLLAMA_URL` changes the local Ollama URL, and `CNA_REMOTE_OLLAMA_URL` can
preconfigure the remote server URL. Gemini accepts `GEMINI_API_KEY` or
`GOOGLE_API_KEY`; otherwise the key is requested without echoing it.

The activity choices are:

- `y`: submit this suggestion
- `a`: submit this suggestion and automatically submit every remaining suggestion
  during this run
- `n`: grade manually in the browser
- `s`: skip without submitting

## Review and safety

AI suggestions can be wrong. Check the assignment, response, grade, and feedback
before submitting. `a` disables per-activity confirmation for the rest of the run;
use it only when you are comfortable allowing automatic submission. Credentials
are requested at runtime and should not be added to source files.

Local Ollama sends prompts to this computer. Remote Ollama sends them to the
configured server; only use a server you trust and never expose its unauthenticated
API to the public internet. Gemini sends assignment prompts and student responses to
Google. Check school privacy rules before using Gemini; Google's free-tier terms may
allow submitted prompts to be used to improve Google products.
