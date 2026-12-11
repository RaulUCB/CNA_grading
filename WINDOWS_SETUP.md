# CNA Writing Grader 1.2.0 — Windows Setup

The grader visits classes, students, and pending writing activities. Local Ollama,
remote Ollama, or Google Gemini suggests `Correto` when an answer is in English,
understandable, and relevant, even if it has grammar mistakes; it suggests
`Incorreto` for non-English, incomprehensible, or irrelevant responses. The app asks
for your CNA login at runtime. Review each suggestion before submitting; the optional
`a` choice enables automatic submission for the remainder of that run.

## Use the standalone app

The app ZIP includes Python and Playwright's Chromium browser, but does not include
an AI service or model. Choose one backend below.

### Local Ollama

1. Download the Windows installer from the [official Ollama download page](https://ollama.com/download/windows).
2. Run `OllamaSetup.exe` and follow the installer. Open or leave the Ollama app
   running while you use the grader.
3. Open PowerShell and install the recommended model:

```powershell
ollama pull qwen2.5:3b
```

   The grader defaults to `qwen2.5:3b`; if that model is missing but another model
   is installed, it automatically retries with the first installed model. For
   consistent results, install and use the recommended model.

The local server defaults to `http://localhost:11434`. To use another local Ollama
server or model, set these variables in PowerShell before starting the app:

```powershell
$env:CNA_OLLAMA_URL = "http://localhost:11434"
$env:CNA_GRADING_MODEL = "llama3.2:3b"
```

### Remote Ollama

Install Ollama and a model on the remote computer, then ensure this Windows computer
can reach its Ollama API over a trusted private network. Start the app and choose
`2`, then enter the server URL, for example `http://100.64.0.10:11434`. To skip the
URL prompt, set it for the current PowerShell session before launching:

```powershell
$env:CNA_REMOTE_OLLAMA_URL = "http://100.64.0.10:11434"
```

Ollama's API does not provide built-in authentication. Do not expose port `11434` to
the public internet; restrict access to a trusted private network and firewall rules.

### Google Gemini

Create an API key in [Google AI Studio](https://aistudio.google.com/apikey), then
choose `3` when the app prompts for a backend and enter the key in the hidden prompt.
To avoid entering it each run, set it in the current PowerShell session before
launching:

```powershell
$env:GEMINI_API_KEY = "your-api-key"
```

`GOOGLE_API_KEY` is also recognized. Gemini sends assignment prompts and student
responses to Google. Google's free-tier terms may allow submitted prompts to be used
to improve Google products; use Gemini only if your school's privacy rules allow it.
Do not store an API key in source code or share it.

### Start grading

Download and extract `CNAWritingGrader-win-x64.zip`, then run `CNAWritingGrader.exe`
from the extracted folder. Keep the whole folder together; it contains the app
runtime and Chromium browser. On launch, edit optional instructions and click
**Start grading**, then choose the backend in the console and enter CNA credentials.

For each suggestion, press `y` to submit it, `a` to submit it and automatically
approve the rest of the run, `n` to grade manually in the browser, or `s` to skip.
Review every suggestion; AI grades can be wrong.

   If `qwen2.5:3b` is not installed, the app automatically retries with the first
   model Ollama reports as installed. It prints the selected fallback model in the
   console. To force a particular installed model, set `CNA_GRADING_MODEL` in
   PowerShell before launching the EXE, for example:

   ```powershell
   $env:CNA_GRADING_MODEL = "llama3.2:3b"
   .\CNAWritingGrader.exe
   ```

At startup, enter optional additional instructions for the AI. They are saved in
`%APPDATA%\CNA Writing Grader\settings.json` and used in future runs. These
instructions supplement, and do not replace, the grader's core rules.

Use **Check for updates** to compare the app version with the latest published
GitHub release. If a newer release is available, open its page, download the new
ZIP, close the app, and replace the old extracted folder. Updates are not installed
automatically. No release will be reported until one has been published on GitHub.

## Build the standalone app from source

Install Python 3.11 or newer, then open PowerShell in the source folder and run:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
.\build_windows.ps1
```

For manual runtime setup instead, install `requirements.txt` and Chromium:

```powershell
python -m pip install -r requirements.txt
python -m playwright install chromium
```

`requirements.txt` contains Playwright. Ollama and Gemini requests use Python's
standard library, so neither backend needs an additional Python package. The build
script installs its packaging dependencies, downloads Chromium, and creates:

- `dist\CNAWritingGrader\CNAWritingGrader.exe` and its required app files
- `dist\CNAWritingGrader-win-x64.zip`, ready to distribute or attach to a GitHub release

The app runs grading interactions in a console, so keep the console window open.
To publish a release, update `APP_VERSION` and `CHANGELOG.md`, then push a version
tag such as `v1.3.0`. The GitHub Actions workflow runs the tests, builds the Windows
ZIP, and publishes it as a GitHub release asset. Check the Actions run before
sharing the release page. See [CHANGELOG.md](./CHANGELOG.md) for release history.

If PowerShell blocks environment activation, run this once in that PowerShell window and activate again:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Keep Ollama running while the app runs. Log in when prompted. For each AI
suggestion, review the assignment, response, grade, and feedback in the terminal.
Press `y` then Enter to submit the suggested grade in CNA. Press `a` to submit
the current suggestion and automatically submit the remaining suggestions in that
run, `n` to edit and submit manually, or `s` to skip without submitting. At the
end, the program reports suggestions, submitted grades, manually graded
activities, skipped activities, and non-editable activities.

## Notes

- Ollama and its models are installed separately; neither is included in the app.
   Models run on the selected Ollama computer. Their speed and grading quality depend
   on the computer and selected model.
- Do not use the app unattended: AI suggestions can be wrong. Review each suggested
  grade and feedback before confirming submission.
