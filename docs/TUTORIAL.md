# Glide tutorial

From download to your first real task in about ten minutes. No API key is needed for the first four steps.

**Contents:** [Install](#1-install) · [First run](#2-first-run) · [The popover](#3-the-popover) · [Your first task](#4-your-first-task-no-key) · [Use a real model](#5-use-a-real-model) · [Talk to it](#6-talk-to-it) · [The four modes](#7-the-four-modes) · [Stopping and safety](#8-stopping-and-safety) · [Make it yours](#9-make-it-yours) · [Troubleshooting](#10-troubleshooting)

---

## 1. Install

1. Download **Glide-macOS.dmg** from the [latest release](https://github.com/nishankk18/glide/releases/latest). It needs an Apple silicon Mac on macOS 14 or later.
2. Open the DMG and drag Glide to Applications.
3. Open Glide. macOS blocks the first open because Glide is not signed with an Apple Developer ID yet. Go to **System Settings > Privacy & Security** and click **Open Anyway**. You only do this once.

Prefer to build it yourself? See [Quick start](../README.md#-quick-start).

## 2. First run

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="images/onboarding-welcome-dark.png">
    <img src="images/onboarding-welcome-light.png" alt="Glide welcome screen with a Get started button" width="420">
  </picture>
</p>

Onboarding has six short steps. You can change every choice later in Settings.

| Step | What to do |
| :--- | :--- |
| **Model** | Click **Just looking? Use the Demo model**. It is scripted, needs no key and sends nothing. |
| **What is shared** | Read who would receive your screen and voice, then accept. With the Demo model, nothing leaves your Mac. |
| **Permissions** | Grant Screen Recording, Accessibility and Microphone. Each button opens the right page in System Settings. |
| **Voice** | Leave the defaults. Spoken replies are off unless you turn them on. |
| **Modes** | Leave **Background** selected. |
| **Try it safely** | Click **Show me**. Glide searches a practice app while your pointer stays where it is. |

<p align="center">
  <img src="images/demo.gif" alt="The practice run: Glide types Jev into a search field and presses Search" width="640">
</p>

## 3. The popover

Click the Glide icon in the menu bar, or press **⇧⌘Space** from any app.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="images/popover-dark.png">
    <img src="images/popover-light.png" alt="The Glide popover with its ask field, mode switch, running task and recent tasks" width="320">
  </picture>
</p>

From top to bottom:

- **Status line.** What Glide is sending and to whom, at all times.
- **Ask field.** Type a request and press Return, or click the microphone.
- **Live.** An always-on voice and screen session (preview). Leave it off for now.
- **Mode switch.** Dry-run, Background, Drive or Guide. See [The four modes](#7-the-four-modes).
- **Now.** The running task, step by step, with a **Stop** button.
- **Recent.** Finished tasks. **History** shows all of them.

## 4. Your first task (no key)

Some requests never touch a model. Glide recognises them and runs them in about a millisecond.

1. Open a long web page in Safari.
2. Open the popover and type `scroll down`, then press Return.
3. Try `next tab`, `zoom in`, or `open Notes`.

| Say or type | What happens |
| :--- | :--- |
| scroll up / scroll down | Scrolls where your pointer is |
| next tab, previous tab | Switches tabs |
| zoom in, zoom out | ⌘= and ⌘- |
| press cmd+t | Presses that shortcut |
| type hello | Types the text |
| open Safari, open the Downloads folder | Opens the app or folder |
| again, a little more | Repeats the last scroll, or half of it |
| go back, reload, new tab, close this tab, reopen the closed tab | The browser shortcut (Mac) |
| undo, copy, paste, select all, save, find, print | The app shortcut (Mac) |
| minimize, hide, full screen, close this window | Acts on the window in front (Mac) |
| scroll to the top, scroll to the bottom | Goes all the way |
| go to github.com, search YouTube for gliders, google tide times | Opens the page in your browser (Mac) |
| go to the third tab, bookmark this page | In a browser (Mac) |
| minimize. scroll down. | Several instant commands in one breath run in order |
| search for invoice | In an app or page with one search field and a Search button |
| click the Learn more link, press Save | Presses that button, link or checkbox in the app in front, by its name |
| type Alex in the Name field, then press Save | Fills the named field, then presses the named button |

The last two work when each name matches exactly one thing on screen. If a name is unclear or missing, the request goes to the model instead.

## 5. Use a real model

The Demo model only shows the mechanics. For real tasks, pick a model in **Settings > Models**.

| If you have | Choose | You need |
| :--- | :--- | :--- |
| Nothing yet | **OpenRouter** | One key from openrouter.ai gives you most models |
| An OpenAI, Anthropic or Gemini key | That provider | Paste the key; it is saved in your login Keychain |
| A ChatGPT plan | **Use my ChatGPT plan** | The Codex CLI installed and signed in (`codex login`) |
| A wish to keep everything local | **Ollama** | Ollama running on this Mac with a vision model |

### Fully local: nothing leaves your Mac

This is the setup Glide is tested with on an Apple silicon Mac with 24 GB of memory.

```bash
brew install ollama
```

```bash
brew services start ollama
```

```bash
ollama pull bonsai-2:27b
```

Then in **Settings > Models** choose **Local** and enter `bonsai-2:27b` as the model. For voice, open **Settings > Voice**, download **Parakeet** and select it.

What to expect: a short task in a native app (type into a field and press a button, a sum in Calculator) takes about 6 to 15 seconds, and clicking a link on a web page in Chrome about 15 seconds. Smaller models answer faster and get more wrong: `qwen2.5vl:7b` skipped steps in the same tests. For speed close to a hosted product, use a hosted model.

Then try a real request, in this order:

1. Switch the mode to **Dry-run** and ask: `find the Downloads folder in Finder`. Glide shows where it would click and clicks nothing.
2. When the plan looks right, switch to **Background** and ask again. It now acts, and your pointer does not move.

Write requests the way you would ask a colleague: say the app and the outcome. "In Mail, find the latest invoice from Kitehouse" works better than "invoice".

## 6. Talk to it

**Hold ⌃Space**, speak, and let go. That works from any app. On a Mac with more than one keyboard layout the default is **⌃⇧Space**, because macOS uses ⌃Space to switch layouts there. Change it in **Settings > Shortcuts**.

- **Keep your voice on your Mac.** In **Settings > Voice**, download a speech model (Parakeet is the recommended one) and pick it. Transcription then runs offline.
- **Only a Gemini key?** Voice works: Glide transcribes with Gemini, which already receives your screen.
- **Another language.** Set the language in the brain's config file, `~/.config/glide/config.toml`:

  ```toml
  stt_language = "fr"
  ```

- **Names it keeps misspelling.** List them in the same file:

  ```toml
  stt_words = ["Jev", "Kitehouse", "Kubernetes"]
  ```

Quit and reopen Glide after changing that file.

## 7. The four modes

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="images/onboarding-modes-dark.png">
    <img src="images/onboarding-modes-light.png" alt="Glide's mode choice in onboarding" width="420">
  </picture>
</p>

| Mode | What Glide does | Your pointer | Use it when |
| :--- | :--- | :--- | :--- |
| **Dry-run** | Plans and shows where it would act. Clicks nothing. | Untouched | You are trying a new kind of request |
| **Background** | Acts inside the target app while another app stays in front | Never moves | Everyday use; you keep working |
| **Drive** | Uses the real mouse and keyboard | Moves | An app does not respond in Background. Turn on **Allow Drive mode** in Settings first |
| **Guide** | Explains, points, circles and numbers the steps. Never acts. | Never moves | You want to learn how to do it yourself |

<p align="center">
  <img src="images/guide.gif" alt="Guide mode drawing a pointer, labels, a circle, an arrow and numbered steps over an app" width="640">
</p>

## 8. Stopping and safety

- **Esc twice** within one second stops everything, in every mode.
- **Touch the mouse or keyboard** in Drive or Dry-run and Glide lets go. In Background you keep working and Glide keeps going; Esc twice still stops it.
- **Glide asks first** before sending a message or email, deleting, paying, or typing a password. A countdown pill appears with **Cancel** and **Now**.
- **Password fields are never read or sent.**
- **Private mode** (**Settings > Privacy**) shares one app's windows only and blacks out the rest.

The full picture of what leaves your Mac is in the [README](../README.md#what-leaves-your-computer).

## 9. Make it yours

The Terminal commands in this section need the `glide` command, which a source build puts in `.venv/bin`. The downloaded app covers the same things in Settings, except the MCP server and `replay`.

**Per-app notes** are standing instructions that apply in one app only. Add them in **Settings > Privacy > Notes for one app**, or from Terminal:

```bash
glide notes add Mail "Sign emails with 'Best, Sam'"
```

**Use Glide from other AI tools.** Glide has an MCP server, so Claude Code, Codex and Cursor can watch the screen and run tasks through the same safety checks:

```bash
claude mcp add glide -- glide mcp
```

**See how fast it was.** Every action is timed and logged on your Mac:

```bash
glide replay runs/
```

## 10. Troubleshooting

| Problem | Fix |
| :--- | :--- |
| macOS says Glide cannot be opened | System Settings > Privacy & Security > **Open Anyway** |
| Glide cannot see the screen, or clicks do nothing | Check Screen Recording and Accessibility in System Settings > Privacy & Security. If you rebuilt Glide from source, grant them again: macOS ties them to each build |
| A task stops with "Glide has no Accessibility permission" | Turn Glide on under System Settings > Privacy & Security > Accessibility, then reopen Glide. Glide asks macOS for this itself the first time it connects |
| "Ollama is not running" | Open the Ollama app, or run `brew services start ollama` |
| Glide acts on a system pop-up instead of your app | A macOS permission pop-up is in front. Answer it yourself; Glide will not click Allow for you |
| "Cannot find its brain" | Built from source? Run `make app` in the Glide folder, then click Retry |
| Push to talk does nothing | Check Microphone permission, and that ⌃Space is not taken by the input-source switcher (use ⌃⇧Space) |
| Voice is transcribed in the wrong language | Set `stt_language` as shown in [Talk to it](#6-talk-to-it) |
| A step shows done but nothing happened in Background | Try the same request in **Drive** mode, and please [report it](https://github.com/nishankk18/glide/issues/new) with the app's name |
| Not sure what is wrong | Run `make doctor` (source build). It lists what is missing in plain words |

The brain's log is at `~/Library/Logs/Glide/brain.log`.
