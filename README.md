<div align="center">

<img src="docs/images/icon.png" alt="Glide logo" width="96" height="96">

# Glide

### Talk, it clicks.

**The open-source OpenAI Skydive alternative: a voice and screen AI agent for macOS that works with any model.** Say what you want done; Glide watches your screen, plans with the model you choose (OpenAI, Anthropic, Gemini, OpenRouter or one on your own Mac) and does it, behind a safety gate you can stop with Esc twice.

<p>
  <a href="https://github.com/nishankk18/glide/stargazers"><img src="https://img.shields.io/github/stars/nishankk18/glide?style=flat-square&color=12B5A6&logo=github&logoColor=white&label=Stars&labelColor=0E1222" alt="GitHub stars"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-12B5A6?style=flat-square&labelColor=0E1222" alt="License: MIT"></a>
  <a href="https://github.com/nishankk18/glide/commits/main"><img src="https://img.shields.io/github/last-commit/nishankk18/glide?style=flat-square&labelColor=0E1222" alt="Last commit"></a>
  <a href="https://github.com/nishankk18/glide/actions/workflows/ci.yml"><img src="https://img.shields.io/github/actions/workflow/status/nishankk18/glide/ci.yml?branch=main&style=flat-square&label=CI&labelColor=0E1222" alt="CI status"></a>
  <img src="https://img.shields.io/badge/macOS-14%2B-000000?style=flat-square&logo=apple&logoColor=white&labelColor=0E1222" alt="macOS 14 or later">
  <img src="https://img.shields.io/badge/Swift-6-F05138?style=flat-square&logo=swift&logoColor=white&labelColor=0E1222" alt="Swift">
  <img src="https://img.shields.io/badge/Python-3.11%2B-3776AB?style=flat-square&logo=python&logoColor=white&labelColor=0E1222" alt="Python 3.11 or later">
  <a href="CONTRIBUTING.md"><img src="https://img.shields.io/badge/PRs-welcome-12B5A6?style=flat-square&labelColor=0E1222" alt="PRs welcome"></a>
</p>

<p>
  <a href="#-quick-start"><b>Quick start</b></a> ·
  <a href="docs/TUTORIAL.md"><b>Tutorial</b></a> ·
  <a href="#-features"><b>Features</b></a> ·
  <a href="#-screenshots"><b>Screenshots</b></a> ·
  <a href="#-whats-new"><b>What's new</b></a> ·
  <a href="#use-any-model"><b>Models</b></a> ·
  <a href="#safety"><b>Safety</b></a> ·
  <a href="#faq"><b>FAQ</b></a> ·
  <a href="https://github.com/nishankk18/glide/issues/new"><b>Report a bug</b></a>
</p>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/guide-dark.png">
  <img src="docs/images/guide-light.png" alt="Glide in Guide mode on a practice app: numbered steps, a highlighted Search button, a circled result and an arrow to Send, with a Two steps answer card" width="100%">
</picture>

<sub><i>Guide mode on the practice app: Glide points, circles and numbers the steps, and never clicks for you.</i></sub>

<p>⭐ <em>If Glide is useful to you, a star helps other people find it.</em></p>

</div>

---

<p align="center">
  <img src="docs/images/demo.gif" alt="Glide demo on the practice app: the companion flies to the search field, types Jev, presses Search and the result appears" width="100%">
  <br><em>Ask for "Jev" → Glide types it → presses Search → done. Your pointer never moves.</em>
</p>

## 🤔 Why Glide

| 0 | 0 | 4 | 10+ | 2,225 |
| :---: | :---: | :---: | :---: | :---: |
| telemetry | vendor SDKs | input modes | model providers | automated tests passing |

Most screen agents are closed, tied to one model vendor and sold as a monthly plan. Glide is the opposite on each count:

| The usual trade-off | What Glide does |
| :--- | :--- |
| One vendor's models only | One `vendor:model` string picks the planner: OpenAI, Anthropic, Gemini, OpenRouter, DeepSeek, Ollama, LM Studio, vLLM or any OpenAI-compatible server. |
| A subscription on top of model costs | MIT licensed and free. You pay only for the model you use, or nothing with a local one. |
| Screenshot, wait, click, repeat | The screen streams continuously, and each command runs the moment the model finishes writing its line. |
| "Trust us" about your screen | One plain disclosure before the first frame, a menu-bar label showing what goes where, Private mode for a single app, and no telemetry. |
| An agent that grabs your mouse | Background mode acts inside the target app while your pointer stays put. Esc twice stops everything. |

## 🚀 Quick start

<p>
  <a href="https://github.com/nishankk18/glide/releases/latest/download/Glide-macOS.dmg"><img src="https://img.shields.io/badge/Download-Glide%20for%20macOS-12B5A6?style=for-the-badge&logo=apple&logoColor=white&labelColor=0E1222" alt="Download Glide for macOS (DMG)"></a>
</p>

**Download** (Apple silicon, macOS 14 or later): open the DMG and drag Glide to Applications. Glide is not signed with an Apple Developer ID yet, so macOS blocks the first open: go to System Settings > Privacy & Security and click **Open Anyway**. Once is enough. The app carries its own brain, so no developer tools are needed.

**Or build from source.** You need the Command Line Tools (`xcode-select --install`, no Xcode) and Python 3.11+ or [uv](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/nishankk18/glide && cd glide
make app                      # Python brain in .venv + Glide.app, one command
open app/build/Glide.app
```

New to Glide? The **[tutorial](docs/TUTORIAL.md)** goes from download to your first real task in about ten minutes.

No API key yet? Pick **Demo** in onboarding: a scripted model that needs no key and no network. Or stay in the terminal:

```bash
make demo                     # scripted dry run, no key needed
make doctor                   # what is missing, and how to fix it, in plain words
```

> [!NOTE]
> A source build is ad-hoc signed on your Mac. `make app-stable` keeps the permissions you grant across rebuilds.

The app starts its own brain. Onboarding asks for three permissions, lets you pick a model and paste its key (saved in your login Keychain), tells you plainly what it will send and to whom (see [What leaves your computer](#what-leaves-your-computer)), then runs a **dry run** on a practice app that touches nothing on your Mac.

## ✨ Features

<table>
<tr>
<td width="50%" valign="top">

### 🎙️ Talk or type
- **Push to talk**: hold ⌃Space from any app, let go when you are done
- Starts acting while you are still talking
- **Voice can stay on your Mac** with a local Whisper, Parakeet or Canary model
- Speak your own language; commands stay English
- Spoken replies, off by default

</td>
<td width="50%" valign="top">

### 🧠 Any model
- OpenAI, Anthropic, Gemini, OpenRouter, DeepSeek
- Local: Ollama, LM Studio, vLLM, any OpenAI-compatible server
- Your ChatGPT plan through the Codex CLI, with no API key
- A small, fast **decision model** answers yes/no questions so the big model only plans
- No vendor SDKs: every adapter is a thin HTTP client

</td>
</tr>
<tr>
<td width="50%" valign="top">

### 🖱️ Four ways to act
- **Dry-run**: shows what it would do, clicks nothing
- **Background**: works inside the target app, your pointer never moves
- **Drive**: real mouse and keyboard, opt-in
- **Guide**: explains, points and draws, never acts

</td>
<td width="50%" valign="top">

### ⚡ Built to feel fast
- Continuous, change-gated screen stream instead of screenshot turns
- Commands run line by line as the model writes them
- **Instant commands** ("scroll down", "next tab", "open Safari") skip the model and run in about a millisecond
- Six timing clocks per action, logged locally

</td>
</tr>
<tr>
<td width="50%" valign="top">

### 🛡️ Safety first
- Asks before sending, deleting, paying or entering credentials
- **Esc twice** stops everything, in every mode
- Your own mouse or keyboard input takes over
- Password fields are never read or sent
- The command line stays dry-run unless you pass `--live`

</td>
<td width="50%" valign="top">

### 🔌 Works with your tools
- **MCP server**: Claude Code, Codex and Cursor can watch the screen and run tasks through the same safety gate
- A local WebSocket **brain server** you can run anywhere
- Headless client for scripts and CI
- Per-app notes: instructions that apply in one app only

</td>
</tr>
</table>

## 📸 Screenshots

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/images/onboarding-welcome-dark.png">
    <img src="docs/images/onboarding-welcome-light.png" alt="Glide welcome screen: Say what you want done. Glide sees your screen and does it." width="49%">
  </picture>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/images/onboarding-try-done-dark.png">
    <img src="docs/images/onboarding-try-done-light.png" alt="Glide onboarding, step 6 of 6: Try it safely on a practice app. Done, your pointer never moved." width="49%">
  </picture>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/images/popover-dark.png">
    <img src="docs/images/popover-light.png" alt="The Glide menu-bar popover: an ask field with a microphone, the Dry-run, Background, Drive and Guide switch, a running task with its steps and a Stop button, and recent tasks" width="360">
  </picture>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/images/settings-dark.png">
    <img src="docs/images/settings-light.png" alt="Glide Settings: a plain sidebar and the General pane with input mode, speed and drawing options" width="560">
  </picture>
</p>

<p align="center"><sub><i>Welcome · the practice run that ends onboarding · the menu-bar popover · Settings. Both are rendered by the app itself (`GlideApp --render-onboarding`).</i></sub></p>

<p align="center">
  <img src="docs/images/guide.gif" alt="Glide Guide mode: a pointer, a label, a circle, an arrow and numbered steps appear over a practice app, ending with a Two steps answer card" width="100%">
  <br><sub><i>Guide mode: point, label, circle, arrow, numbered steps. Frames are rendered by the app's own renderer, not a screen recording.</i></sub>
</p>

## 🔧 What's new

New in this release:

| Change | What it does |
| :--- | :--- |
| **Pasted click commands keep their meaning** | "right click" and "double click" written with a tab or a non-breaking space used to run as a plain left click. They now run as written. |
| **Mistyped numeric settings fail politely** | `GLIDE_FPS=four` used to end in a Python traceback. It now prints `GLIDE_FPS must be a number` and exits like any other config error. |
| **Custom words for speech-to-text** | List names and jargon once (`stt_words = ["Jev", "Kubernetes"]`) and every transcription call gets them as a spelling hint: OpenAI, Groq, Gemini and the local Whisper server. Capped at 50 words, and a config file in a cloned repo cannot set it. |
| **Voice works with only a Gemini key** | With Gemini as your model and no OpenAI key, push to talk used to fail asking for one. Glide now transcribes with Gemini, the company that already receives your screen. |
| **Honest steps** | A step used to read "done" when nothing was typed (no Accessibility permission, or no field had focus). Glide now says what is missing, asks macOS for Accessibility itself, and stops a run that only repeats itself. |
| **Named elements on the whole screen** | The app in front has its buttons and fields listed by name each turn, not only in Private mode, so a model writes `type #1 "Jev"` and `press #2` instead of guessing pixels. |
| **Local models that finish the job** | For Ollama, LM Studio and vLLM: a one-word "is it finished?" check, planning from the element list without re-reading the screenshot, tolerance for copied syntax (`click 10 20 [left]`), and a plain message when the server is not running. On a 24 GB M4 Pro, `bonsai-2:27b` completed 12 of 12 native-app tasks (6 to 15 s each) and 4 of 4 real link clicks in Chrome (15 s each); `qwen2.5vl:7b` is faster and unreliable. |
| **Web forms** | A page's own fields and buttons are listed ahead of the browser's tabs and toolbar, and `type #N` writes into that exact field (it used to write into whichever field had focus). A page's buttons, links and fields that are scrolled out of view are listed too, so they are pressed by name with no scrolling. Checked on test pages in Chrome: a link, two fields and Save, a checkbox, and a link far below the fold, each in 14 to 25 s with a local model. |
| **Everyday requests need no model** | "go back", "close this tab", "save", "go to github.com", "search YouTube for gliders", "open Notes" and "type Alex in the Name field, then press Save" run at once: about 0.06 seconds for a shortcut and 0.6 for a web form. On a list of 166 everyday requests, 130 now run this way (35 before). Anything unclear still goes to the model. |
| **Done means done** | Background shortcuts run through the app's own menu, and a new request always means the app in front. Before, "minimize this window" could be sent to an app that had already quit and still be reported as done. |
| **Stays in the app you mean** | "Search for invoice in Notes" starts in Notes even when another app is in front, and the task stays there if you switch away. Return in a message box asks first, since it can send. |
| **Local model, twice as fast** | A model on your Mac gets short instructions written for it and one quick finished check. A Wikipedia search takes 7.5 seconds instead of 33, and a two-step task in an app 7 instead of 17 (M4 Pro, bonsai-2:27b). |
| **System prompts do not stop it** | While a macOS password or permission prompt is in front, Glide keeps working in the app behind it and never acts in the prompt: that stays yours to answer. Checked with a Software Update password prompt on screen. |
| **Local model stays loaded** | With an Ollama model, Glide loads it when it starts and keeps it loaded, so a request after a pause no longer waits 15 to 20 seconds for a reload. It also reads its instructions into the model at start, which takes the first request from 27 seconds to 12. This holds the model in memory while Glide runs. |
| **Guards for weak models** | A repeated `#N` that now names a different element is refused, and a pixel click from a turn that had no screenshot never runs. |
| **Browsers and Electron apps by name** | Glide asks Chrome-family browsers and Electron apps to expose their page elements, so links, buttons and the address bar are listed like a native app's. |
| **Voice with no key** | When no key covers speech-to-text, a speech model already downloaded to your Mac is used automatically. Spoken instant commands run in well under a second after the first, and a command heard with a question mark ("Zoom in?") still runs. |
| **A glider for a cursor** | The companion is a paper glider whose nose is the pointer tip, in the overlay, the menu bar and the app icon. |
| **Its own look** | Ink on paper with a dot-grid stage and a glide path. Teal is kept for the companion and what it is doing right now; buttons, switches and finished steps are ink. Settings follows your Mac's accent colour. Contrast tests pass in light and dark. |
| **A tutorial** | [docs/TUTORIAL.md](docs/TUTORIAL.md): install, first run, modes, voice, safety and troubleshooting. |
| **Tests for all of it** | 1,848 Python and 377 Swift tests, all passing. |

## How it works

```mermaid
flowchart LR
    S[Screen stream<br/>change-gated, timestamped] --> P
    V[Voice<br/>partial transcripts] --> D
    D{Decision model<br/>for me? done? risky?} --> P
    P[Planner model<br/>one command per line] -->|each line as it is written| G
    D --> G
    G[Safety gate<br/>rules, risk, confirmation] --> E[Executor<br/>mouse and keyboard]
    E --> M[Your Mac]
    M -->|fresh frames| S
    U[You: Esc twice,<br/>mouse or keyboard] -.->|stop or pause| E
```

## Everything in detail

- **Native macOS app.** A menu-bar app with push to talk (hold the talk shortcut, ⌃Space by default), an on-screen companion that shows where it is about to act, and four input modes: Dry-run, Background (works inside another app while your pointer stays put), Drive, and Guide (explains, points and draws, never acts). See [The macOS app](#the-macos-app).
- **Spoken replies, off by default.** Answers are written on screen. Turn on Speak replies (Settings > Voice) and every reply is spoken as it arrives, on your Mac with no key and no network. An OpenAI voice is optional. The talk shortcut (⌃Space by default) or Esc stops it at once.
- **Any model.** One `vendor:model` string picks the planner: OpenAI, Anthropic, Gemini, OpenRouter, Ollama, LM Studio, vLLM or any OpenAI-compatible server. Or your ChatGPT plan, with no API key, through the Codex CLI you already signed in with. No vendor SDKs; every adapter is a thin HTTP client.
- **Continuous screen.** ScreenCaptureKit capture that only sends changed frames, downscaled and timestamped. Retina and multi-display aware. Hide any app from capture with `--exclude-app <bundle id>`.
- **Voice in.** Live microphone or a WAV file. Partial transcripts are checked while you speak, and the agent starts as soon as the request is complete.
- **Voice that stays on your Mac.** `--stt whisper-local` (Settings > Voice > "Voice stays on this Mac") turns speech into text on a local Whisper server on 127.0.0.1; other hosts, redirects and proxies are refused. See [Voice that stays on your Mac](#voice-that-stays-on-your-mac).
- **Speak your language.** `--stt-language es` (or fr, de, pt-BR, ar, hi, zh, ja, ko, ru ...) goes to speech-to-text and tells the planner how to read you; commands stay English.
- **Instant commands, no model.** "Scroll down", "next tab", "zoom in", "press cmd+t", "click", "type hello", "open Safari", and "again" or "a little more" after a scroll run in about a millisecond with no model call and no key, through the same safety gate and mode as everything else. Anything else goes to the model. See [Command grammar](#command-grammar).
- **Commands run as they stream.** The planner writes one command per line (`click`, `type`, `press`, `drag`, `scroll`, ...) and each line runs the moment it is complete.
- **Fast decision model.** Bounded questions (is this speech for me, is the step done, is this action risky, is the plan stale) go to a typed decision backend: OpenAI Decisions, structured output from any provider, TypeSafe, or an offline heuristic.
- **Realtime and computer-use models.** OpenAI Realtime, Gemini Live and Gemini Computer Use are supported providers.
- **Live mode (preview).** An always-on voice and screen session: one realtime model hears you, watches the screen and acts through tools while you talk. See [Live mode](#live-mode-preview).
- **Six clocks.** Every action logs observation, transport, inference, dispatch, app response and feedback time to local JSONL. `glide replay` prints the table; `glide bench` measures capture and provider latency.
- **MCP server.** `glide mcp` lets other agents (Claude Code, Codex, Cursor) watch the screen, start tasks and send commands through the same safety gate. See [Use it from other agents](#use-it-from-other-agents-mcp).
- **Brain server.** `glide serve` runs the planner, decision model, safety gate and task list behind a local WebSocket. The macOS app streams frames and audio to it.
- **Out of your way.** The app acts in Background mode by default and asks only before sending, deleting, paying or entering a password. Esc twice stops everything. The command line stays dry-run unless you pass `--live`. See [Safety](#safety).

## Command line

`make app` (or `make brain-only` to skip the app) puts the `glide` command in `.venv`. To install by hand instead:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"            # add ,voice for the microphone: ".[dev,voice]"
```

Grant Screen Recording, Accessibility and Input Monitoring to the terminal you run it from, then check your setup. `doctor` shows permissions, which API keys it can see (names only, never values), the selected model and whether its key is available (here, and in the app), and which models answer, then lists what to fix in plain words, with the exact System Settings page to open:

```bash
glide doctor
```

Dry run on your real screen. It prints the commands and the OS events they would cause, and injects nothing:

```bash
export OPENROUTER_API_KEY=...       # and OPENAI_API_KEY for the decision model
glide run --dry-run --text "search for Jev in the browser" \
  --provider openrouter:anthropic/claude-haiku-5.5 --decider openai:gpt-6-luna
```

When the dry run looks right, go live. Glide asks you to confirm first. Press **Esc twice** within one second to stop everything; touching the mouse or keyboard pauses the agent.

```bash
glide run --live --text "search for Jev in the browser" \
  --provider openrouter:anthropic/claude-haiku-5.5 --decider openai:gpt-6-luna
```

Talk instead of typing:

```bash
glide run --voice --provider gemini:gemini-3.1-flash-lite           # microphone
glide run --voice-file hello.wav --provider gemini:gemini-3.1-flash-lite
glide run --voice-file hola.wav --stt whisper-local --stt-language es   # voice stays on this Mac (below)
glide replay runs/                                                  # timing table of the last run
```

### Voice that stays on your Mac

`--stt whisper-local` (in the app: Settings > Voice > "Voice stays on this Mac") turns speech into text on a Whisper server on this Mac. Glide sends the audio only to a literal loopback address (127.0.0.1 or ::1), never follows a redirect, ignores proxy settings for this call and sends no key. Live mode is refused while it is on, because Live streams the microphone to its model. The text of your request still goes to the model you picked. No model is bundled; install the server once (tested with whisper.cpp v1.9.5, commit `d1be6fde11ac6e0407606b4e42fe72d34add8037`):

```bash
git clone --depth 1 --branch v1.9.5 https://github.com/ggml-org/whisper.cpp
cmake -S whisper.cpp -B whisper.cpp/build -DCMAKE_BUILD_TYPE=Release -DWHISPER_BUILD_SERVER=ON -DWHISPER_SDL2=OFF -DWHISPER_CURL=OFF
cmake --build whisper.cpp/build -j 8 --target whisper-server
curl -L --fail -o whisper.cpp/models/ggml-base.bin \
  https://huggingface.co/ggerganov/whisper.cpp/resolve/5359861c739e955e79d9a303bcbc70fb988958b1/ggml-base.bin
shasum -a 256 whisper.cpp/models/ggml-base.bin   # 60ed5bc3dd14eea856493d334349b405782ddcaf0028d4b5df4088345fba2efe
whisper.cpp/build/bin/whisper-server --host 127.0.0.1 --port 8178 \
  --inference-path /v1/audio/transcriptions -l auto -m whisper.cpp/models/ggml-base.bin
glide doctor --stt whisper-local --stt-language es   # does the local server answer?
```

Use a multilingual model (not `.en`) for other languages, and `-l auto` (the server's own default is English). Another port: `GLIDE_WHISPER_LOCAL_BASE_URL=http://127.0.0.1:PORT/v1`. `--stt-language` takes an ISO 639-1 code (`es`, `fr`, `de`, `pt-BR`, `ar`, `hi`, `zh`, `ja`, `ko`, `ru` ...).

Per-app notes are instructions the model follows in one app only. They are sent with a request only while that app is the target app or in front, never for other apps, and they never turn confirmations off. Up to 10 apps, 5 notes each; stored in `~/.glide/app-notes.json`. In the app: Settings > Privacy > Notes for one app, which lists the apps that are running under the names your Mac gives them (so on a French Mac, Mail is Courrier). Set `app_notes = false` in the config to never send them:

```bash
glide notes add Mail "Sign emails with 'Best, Sam'"
glide notes                                                         # list them
glide notes remove Mail                                             # or: glide notes clear
```

## Live mode (preview)

Live mode keeps one realtime multimodal model connected: it hears you continuously, sees the screen as it changes (about one frame per second while you talk, fewer when idle) and acts through tool calls while you are still speaking. It is separate from the `--live` flag, which only turns off dry-run.

- **Tools.** `act` runs command lines, `find` resolves a described target from the target app's accessibility tree first and falls back to a grounding model, `check` asks the decision model whether something is done, `say` shows text in the speech bubble, and `task` hands longer multi-step work to the regular planner.
- **Same safety.** Every action goes through the same gate as the rest of Glide: confirmation for sends, deletes, payments and credentials, the Dry-run, Background and Drive modes, and Esc twice. Raw coordinates are only accepted near something `find` returned.
- **Privacy.** Live streams your voice and the whole screen to the Live model while it is on. In Private mode only the app you pick is captured and read: accessibility lookups read that app only and anything outside its windows is masked out of the frames. Password field values are never read in either mode.
- **Providers.** `live_provider` in `glide.toml`: `gemini-live:<model>` (default) or `openai-realtime:<model>`. `qwen:<model>` (Qwen Omni realtime) is experimental and untested: the CLI can use it, the app never offers it. `fake:fixture` runs offline for tests.

Turn it on with **Live** in the app's popover, or headless with `app/build/glide-client connect --target-app FixtureApp --mode background --live`. `glide bench live` compares Live mode with the planner loop on `FixtureApp`. It reports the runs, success rate, and median and p95 latencies. For the first action it also splits the time into capture to model response, model response to input posted, and posted to result back. Add `--clients headless,overlay` to run the same requests with the companion overlay the app shows. Every run, failures included, goes to `results.json`.

Live mode is a preview. Results with real models are still being measured, and the OpenAI Realtime backend has not been run against the live API yet.

## The macOS app

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/images/onboarding-model-dark.png">
    <img src="docs/images/onboarding-model-light.png" alt="Glide onboarding: pick a model and paste its key into the Keychain, or use the Demo model" width="49%">
  </picture>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/images/onboarding-modes-dark.png">
    <img src="docs/images/onboarding-modes-light.png" alt="Glide onboarding: choose how Glide acts, Dry-run, Background, Drive or Guide" width="49%">
  </picture>
</p>

Glide for Mac is a menu-bar app in `app/` (Swift, macOS 14 or later). It captures the screen, streams it with your voice to the Glide brain, and runs the brain's commands. Build it with the Command Line Tools; Xcode is not needed.

```bash
make app                             # .venv brain + app/build/Glide.app, ad-hoc signed
make app-debug                       # same with a faster debug build
```

Every ad-hoc build has a new signature, and macOS ties Screen Recording, Accessibility, Input Monitoring and Microphone to it, so after a rebuild those permissions quietly stop working (System Settings still shows them on, for the old build). If you rebuild often, use `make app-stable`: it creates a self-signed signing identity in its own keychain on the first run (`app/scripts/local-identity.sh`) and signs every later build with it, so the permissions you grant once are kept. The identity stays on your Mac and is not a Developer ID. Switching an existing install from ad-hoc to `make app-stable` needs one last round of granting.

When nothing answers at the brain URL (`ws://127.0.0.1:8765/v1/session` by default), the app starts the brain from this folder's `.venv` (or with `uv run`) using the model you picked, and stops it when you quit. The key you paste in onboarding or Settings is stored in your login Keychain and handed only to that brain process, as its environment: never over the network, never to files or logs. Saving a key or picking another model restarts that brain, so a pasted key works right away. If something is missing, the popover says what to run. The brain's log is `~/Library/Logs/Glide/brain.log`.

To run the brain yourself (another port, a remote machine, your own keys from the environment), start it first and the app uses it as is, or turn off "Start the brain automatically" in Settings. Keys saved in the app are not sent to a brain you started; export them before `glide serve`:

```bash
glide serve --provider openrouter:anthropic/claude-haiku-5.5 --decider openai:gpt-6-luna
```

**Talk: hold ⌃Space** (Control and Space) from any app, and let go when you are done. The default is ⌃⇧Space (Control+Shift+Space) on a Mac with more than one keyboard layout, because macOS switches the input source on ⌃Space there. Or type in the popover. The shortcut is shown on the last onboarding screen, under the popover's ask field and in Settings > Shortcuts. Before you have a model key, try an instant command such as "scroll down" from the onboarding dry run.

If short push-to-talk clips are transcribed in the wrong language, add an ISO 639-1 language code (such as `fr` for French or `zh` for Chinese) at the top level of the brain's `~/.config/glide/config.toml`:

```toml
stt_language = "fr"
```

Names and jargon that speech-to-text keeps misspelling go in the same file, and are sent as a spelling hint with each transcription:

```toml
stt_words = ["Jev", "Kubernetes", "Glide"]
```

Restart the brain for the change to take effect (quit and reopen the app if it starts the brain for you). For a brain you start yourself, you can also set `GLIDE_STT_LANGUAGE=fr`. The code goes to speech-to-text (OpenAI, Groq, a compatible server, whisper-local or Gemini) and tells the planner how to read you; Live mode detects the language itself. Leave it unset or empty to keep automatic language detection.

**Permissions.** Onboarding walks you through each one and opens the right System Settings page.

| Permission | Why |
|---|---|
| Screen Recording | frames for the model |
| Accessibility | pressing buttons, focusing fields and inserting text; posting input; noticing when you touch the mouse or keyboard |
| Microphone | push to talk, open only while the talk shortcut (⌃Space by default) is held |
| Input Monitoring | only if macOS refuses the listen-only input tap without it |

**Four modes.** Pick one in the popover.

| Mode | What it does | Your pointer | When you touch the mouse or keyboard |
|---|---|---|---|
| Dry-run | Plans the input and shows the companion at the target. Posts nothing. | untouched | the current command stops |
| Background (app default) | Acts in the app it is working on through Accessibility (press, focus, insert text), else sends input to that app only. Another app can stay in front. | never moves | nothing: keep working in other apps |
| Drive | Uses the real mouse and keyboard, like a person. Needs "Allow Drive mode" in Settings. | moves | you take over: the command stops and held keys and buttons are released |
| Guide | Answers "how do I...?" out loud, then flies the companion to the right spot with a label and can circle, highlight or draw an arrow. Never clicks or types: the app refuses every acting command in this mode. | never moves | nothing: you are meant to follow along |

In every mode, **Esc twice** within one second stops everything. Actions that need your confirmation show a countdown pill with Cancel and Now:

The companion shows what Glide is doing at a glance:

Background mode is tested end to end against `FixtureApp`, a small test app in the package: Glide typed into its search field and pressed Search, the result label read back "Results for Jev" through Accessibility, and the frontmost app stayed the same.

For scripts and CI there is a headless client with the same stack and no UI:

```bash
app/build/glide-client doctor           # permissions, displays, keyboard layout
app/build/glide-client connect --brain ws://127.0.0.1:8765 --mode background --target-app FixtureApp
```

Swift tests run offline (no capture, no microphone, no posted input; one test starts the brain from `.venv` on a free local port when it exists):

```bash
cd app && ./scripts/test.sh                # use this rather than plain `swift test` with only the Command Line Tools
```

## Use it from other agents (MCP)

`glide mcp` serves MCP over stdio. For HTTP, set `GLIDE_MCP_TOKEN` to a random secret generated with `openssl rand -hex 32`, start `glide mcp --http 127.0.0.1:8766`, and send `Authorization: Bearer <token>` on every request to `http://127.0.0.1:8766/mcp`. Put your provider keys in the environment the server starts in. If a client cannot find `glide`, use the full path from `command -v glide`.

Claude Code:

```bash
claude mcp add glide -- glide mcp
```

Codex (`~/.codex/config.toml`):

```toml
[mcp_servers.glide]
command = "glide"
args = ["mcp"]
```

Cursor (`.cursor/mcp.json`):

```json
{ "mcpServers": { "glide": { "command": "glide", "args": ["mcp"] } } }
```

Tools:

| Tool | What it does |
|---|---|
| `glide_observe` | Latest screen frame plus label, mode and tasks |
| `glide_run_task` | Start a task (`text`, `mode`, optional `provider` and `decider`); returns a task id |
| `glide_task_status`, `glide_tasks` | Follow one task or list them |
| `glide_act` | Send command lines, validated and passed through the safety gate |
| `glide_decide` | Ask the decision model typed questions about the current frame |
| `glide_point` | Hand one mouse step (`Click the "Apply" button`) to the optional pointer lane |
| `glide_stop` | Stop the planner and cancel pending commands |
| `glide_set_mode` | Switch between `dry-run`, `background`, `drive` and `guide` while idle |

Run `glide serve` with the app connected and the MCP server drives the app through the same brain. With no app connected, it captures the screen itself and runs in dry-run only.

## Use any model

| Provider string | Uses |
|---|---|
| `openai:<model>` | OpenAI Responses API, streamed |
| `openai-realtime:<model>` | OpenAI Realtime over WebSocket |
| `anthropic:<model>` | Anthropic Messages API, streamed |
| `gemini:<model>` | Google Gemini, streamed |
| `gemini-live:<model>` | Gemini Live API (audio and frames in) |
| `gemini-computer-use:<model>` | Gemini Computer Use, actions converted to commands |
| `openrouter:<model id>` | any model on OpenRouter, e.g. `openrouter:anthropic/claude-haiku-5.5` |
| `deepseek:<model>` | DeepSeek Chat Completions, streamed with thinking off, e.g. `deepseek:deepseek-flash` (`deepseek-v4-pro` cannot read images) |
| `ollama:<model>`, `lmstudio:<model>`, `vllm:<model>`, `openai-compatible:<model>` | local or self-hosted servers |
| `chatgpt:` or `chatgpt:<model>` | your ChatGPT plan, no API key: runs the Codex CLI you installed and signed in with (`codex login`), locked down (no shell, apps, web search or MCP servers, read-only, ephemeral) to one tool that returns command lines. In the app: Settings > Models > Use my ChatGPT plan |

Decision models (`--decider`): `openai:gpt-6-luna` (OpenAI Decisions API), `structured:<provider string>` (JSON answers from any provider above), `jev` (TypeSafe), `jev:openrouter:typesafe/jev-1.14` (Jev through OpenRouter's Decisions API, same OpenRouter key as the planner), `local` (offline heuristics, used when no key is set).

With `run --voice-file`, the decision model checks whether you were addressing Glide. If the model gives no answer, Glide skips that utterance and keeps listening. When the file ends without an accepted request, the command exits with code 3 if transcription or a decision failed, or code 1 for silence or background speech alone.

Speech-to-text (`--stt`) for push to talk: `openai:gpt-4o-mini-transcribe` by default, `deepseek:asr`, `gemini:<model>`, or on this computer, with no key (table below). `glide serve` and the app use `deepseek:asr` by themselves when DeepSeek is the model and no OpenAI key is set. The same goes for Gemini: with a Gemini model and no OpenAI key they use `gemini:`.

| Model | Download | Notes |
|---|---|---|
| `parakeet:v3` | 670 MB | recommended, 25 European languages |
| `canary:180m-flash` | 580 MB | English, French, German or Spanish, following your Mac's language |
| `whisper:small` | 250 MB | 99 languages, weaker on single words |
| `whisper:turbo` | 1.1 GB | 99 languages, slow on Intel Macs |

In the app, download and pick one in Settings > Voice. From the command line: `glide speech-model install parakeet:v3`, then `glide serve --stt parakeet:v3`. The speech engine (ONNX Runtime, about 121 MB) is added by a source install when its Python is 3.12 or 3.13 (`make app`, or `pip install -e '.[local-stt]'`). Nothing installs Python packages later: Settings > Voice only downloads the model. While a model here is in use, your voice stays on this Mac and Live mode stays off. Files come from Hugging Face, pinned to a revision and checked by SHA-256; a copy already downloaded by Handy is reused. After that, transcription is offline. Parakeet and Canary are by NVIDIA (CC BY 4.0), Whisper by OpenAI; the ONNX files are by istupakov and onnx-community.

Keys are read from environment variables (`OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, `GEMINI_API_KEY`, `OPENROUTER_API_KEY`, `DEEPSEEK_API_KEY`, ...) at call time and never written to disk. Use another variable name with `--key-env anthropic=MY_CLAUDE_KEY`. See `.env.example`.

Pointer lane (optional): with `GLIDE_POINTER=dexter` and `GLIDE_DEXTER_URL=ws://host:port/ws` pointing at a running Dexter-1 server, the planner can write `point "Click the \"Apply\" button"` and a small pointer model finds the target. The clicks, scrolls and drags it returns go through the same safety gate and modes. It only sees frames of the one app the client targets. On an M1 Pro (MLX) a step takes about 0.95 s; a 4090-class GPU is built for about 0.13 s. `glide doctor` checks the connection. The instruction text and the app's frames go to that server: for a remote one use `wss://` or an SSH tunnel and set `DEXTER_SERVER_KEY` (server) and `GLIDE_DEXTER_KEY` (Glide); `ws://` to another host is refused unless `GLIDE_DEXTER_ALLOW_CLEARTEXT=1`.

## Why it feels fast

- **Continuous screen, not screenshot turns.** Frames stream in as the screen changes, so the planner always sees a recent picture without waiting for a capture step.
- **Commands dispatched line by line.** The first click runs while the model is still writing the second line.
- **Quick judgments on a decision model.** Yes/no and pick-one questions go to a model built for them instead of the planner. On one screenshot, five typed judgments took 736 ms on the OpenAI Decisions API versus 2,619 ms to first text on the Responses API (single run, not a benchmark).
- **Risk checks overlap with streaming.** Each command is assessed as soon as its line arrives, so safety does not wait for the whole reply.

## Command grammar

```
move X Y            click X Y [left|right|middle] [xN]     double X Y
drag X1 Y1 X2 Y2    scroll X Y DX DY                        type "text"
press KEY[+KEY]     hold KEY | release KEY                  wait MS
hold mouse [left|right|middle] | release mouse
inspect X Y W H     say "short spoken reply"                done "summary"
task add "..." | task activate ID | task done ID | note "..."
point "Click the \"Apply\" button"   (pointer lane, when configured)
press #N            type #N "text"      focus #N             (accessibility element N)
open "Safari"       open "Downloads"                        (open an app or a folder)
point X Y ["label"] | point #N ["label"]                     (Guide mode: show, never act)
circle X Y R        arrow X1 Y1 X2 Y2   highlight X Y W H    clear   (ink on the overlay)
```

**Instant commands.** These requests skip the model: the brain matches them first and sends the lines above through the same safety gate and mode.

| Say or type | Runs |
|---|---|
| scroll up / down [N], scroll down a bit | `scroll` at the pointer (push to talk) or the screen centre |
| next tab, previous tab | `press control+tab`, `press control+shift+tab` |
| zoom in, zoom out | `press cmd+=`, `press cmd+-` |
| press cmd+t, press return | `press ...` |
| click, double click, right click | at the pointer when you release the talk shortcut (⌃Space by default) |
| type hello, type "see you at 5, ok" | `type "..."` (quote text that reads like a task) |
| open Safari, open the Downloads folder | `open "..."`: Background opens without taking focus, Drive brings it forward, Dry-run only checks the name |
| again, a little more | repeats the last scroll (or half of it) within 15 seconds |

Coordinates are screenshot pixels; the executor maps them to screen points. When the app limits itself to one target app, each turn also lists that app's accessibility elements as `#N`, and the model can act on an element by its number instead of guessing pixels. The app checks the element again right before acting and refuses if it changed.

For models that use a 0–1000 grid, Guide scales each point of a pen or marker stroke to the screenshot. It clips the bounds of boxes, highlights, ellipses and eraser marks to the frame. If both ends of a line or arrow land on one pixel, Guide rejects it.

## What leaves your computer

While Glide runs, it streams your screen to the model you pick, like other screen agents. The first time, one screen says so before any frame is sent: "Glide sends your screen, your voice and the text of the app you are using to <provider>, while it is running." You accept it once. While it is connected, the menu bar shows what goes where: "Screen → OpenAI" while it works for you, "Shared with OpenAI when you ask" while idle, and "OpenRouter (Google model)" when a router passes your request on.

| What | Whole screen (default) | Private mode (one app) |
|---|---|---|
| Screen frames | Every window on the display you use | That app's windows only, the rest black |
| Voice | While you hold the talk shortcut (⌃Space by default), or always while Live is on | Same |
| Accessibility text | The app being acted on; never password fields | That app only; never password fields |

| Who gets it | What | How often |
|---|---|---|
| Your model (OpenRouter, OpenAI, Anthropic, Google, DeepSeek) | Newest frame, task, accessibility text, your notes for the app in use | Once per planning turn |
| Live model (Google by default, or OpenAI) | Voice and screen | While Live is on: about 1 frame a second while you talk |
| DeepSeek or Google, if it is your model, no OpenAI key is saved and no speech model on this Mac is selected | Push-to-talk audio | Per push to talk |
| OpenAI, if its key is saved | Push-to-talk audio, unless a speech model on this Mac is selected; the action and frame for the safety check | Per push to talk; per click or typed text |

A local model keeps it all on your Mac. Settings > Privacy switches between the whole screen and Private mode.

## Safety

Glide acts for you and stays out of your way, and you can always stop it:

- **Background by default in the app.** It acts in your apps while your pointer stays put. Dry-run (plans, posts nothing) and Drive (real mouse and keyboard, its own opt-in in Settings) are one click away. The command line stays dry-run unless you pass `--live` and confirm.
- **Asks only before what you cannot undo.** Sending a message or email, deleting, purchases and payments, and entering credentials ask first. Everything else runs without a prompt. Settings > Safety turns confirmations off entirely.
- **Esc twice stops everything.** Press it twice within one second; held keys are released. `--live` refuses to start if it cannot listen for this.
- **Your input wins.** In the CLI and in the app's Drive and Dry-run modes, moving the mouse or typing stops the agent. In Background mode you keep working in other apps while it acts, and Esc twice still stops it. With a gamepad, head pointer or other assistive pointer, set Settings > Safety > Pointer tolerance to Assistive: pointer drift no longer counts as taking over, while a deliberate move, a click or a key still does.
- **Passwords stay out.** Password and secure field values are never read or sent.
- **No telemetry.** Timing logs stay on your machine under `runs/`. Frames go only to the model providers you choose; use a local model if that is not acceptable.
- **MCP stays local.** HTTP binds to `127.0.0.1` and requires a bearer token. Anyone with the token can use the same brain and see screen images. Share it only with trusted clients.

Report vulnerabilities privately; see [SECURITY.md](SECURITY.md).

## FAQ

**Is Glide an open-source alternative to OpenAI Skydive?** Yes. Glide is a free, MIT-licensed computer-use agent for the Mac: you talk or type, it sees your screen and clicks, types and scrolls for you. Unlike a single-vendor product, it works with OpenAI, Anthropic Claude, Google Gemini, OpenRouter, DeepSeek, or a local model through Ollama or LM Studio.

**Can I control my Mac by voice with a local model?** Yes. Pick an Ollama or LM Studio model as the planner and a speech model on this Mac for voice, and nothing leaves the machine.

**Do I need an API key?** Not to try it: the Demo model is scripted and runs offline, and a local model through Ollama needs no key. For real work, one OpenRouter key gives you most models; OpenAI, Anthropic and Gemini keys work directly.

**Where do my keys go?** The app keeps them in your login Keychain and passes the ones the brain needs (your model's key, the Live model's key, and OpenAI's for voice) to the brain it starts, as environment variables of that one process. A brain you start yourself, and the command line, read your environment instead. Keys are never written to files or logs, and provider errors that echo a key back are scrubbed before they are shown or logged.

**What leaves my Mac?** Your whole screen while Glide runs (or one app's windows in Private mode), your voice while you hold the talk shortcut (⌃Space by default) or while Live is on, and the text of the app you are using, sent to the providers you picked. See [What leaves your computer](#what-leaves-your-computer). There is no telemetry. Pick a local model if nothing should leave the machine.

**Will it take over my mouse?** Only in Drive mode, which you have to allow in Settings. Dry-run posts nothing, and Background acts in your apps while your pointer stays put. Esc twice stops everything in every mode.

**What does `network (cache write failed)` mean in `glide models`?** The list is fresh, but Glide could not save it for offline use. Check that the `catalog` folder under your configured `data_dir` is writable, then retry with `--refresh`.

**Do I need Xcode?** No. The Command Line Tools build and test everything.

**The app says it cannot find its brain.** Run `make app` in the Glide folder (it records where the brain lives), then click Retry. `make doctor` explains anything else that is missing.

**Windows or Linux?** Not yet. Glide is macOS 14 or later. An experimental, untested Windows and Linux client lives in `clients/` for contributors.

## Roadmap

- Signed and notarized app downloads, so you do not need to build the app yourself.
- MCP server: more tools and remote brains.
- More providers and decision backends.
- Published latency benchmarks across models.

## Contributing

Pull requests are welcome. Tests run offline with no network and no real input. Read [CONTRIBUTING.md](CONTRIBUTING.md) for setup and the rules that keep this safe to run on people's machines.

```bash
make test                     # Python tests, then Swift tests (CI runs the same on macOS)
```

## ⭐ Star history

<a href="https://star-history.com/#nishankk18/glide&Date">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/svg?repos=nishankk18/glide&type=Date&theme=dark">
    <img src="https://api.star-history.com/svg?repos=nishankk18/glide&type=Date" alt="Glide star history chart" width="100%">
  </picture>
</a>

## License

MIT. See [LICENSE](LICENSE). Glide includes code from the MIT-licensed Freefall project; its copyright notice is kept in the licence file as MIT requires. Glide is an independent project, not affiliated with Freefall or OpenAI.

The optional pointer lane talks to [Dexter-1 0.8B](https://huggingface.co/SteelmanLabs/Dexter-1-0.8B) by Steelman Labs, whose model and [server code](https://github.com/Steelman-Labs/dexter) are licensed under Apache 2.0. Neither is bundled; you run the server yourself.
