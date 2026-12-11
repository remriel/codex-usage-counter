# Codex Usage Counter

![Codex Usage Counter on Windows with usage limits and reset countdowns](screenshots/counter.png)

**[Download the latest Windows app](https://github.com/remriel/codex-usage-counter/releases/latest)** · [Screenshots](#screenshots) · [Usage details](#what-it-does)

A live Windows tray counter for Codex 5-hour and weekly usage, rates, ETAs, reset countdowns, and token activity.

**Cloud tracking:** Account allowances are refreshed every 15 seconds through your installed Codex app-server, including usage from Codex Cloud. Keep the counter running on Windows and keep Codex signed in to the selected profile. Local JSONL telemetry remains available as a fallback.

## What it does

- Shows the remaining prepaid Codex credits in the main window when Codex reports a balance or unlimited access. Displays Unavailable when the account response is missing, stale, or unreachable.
- Shows independent 5-hour and weekly Codex allowance percentages, reset countdowns, pace, and ETA.
- Shows the currently tracked model and reasoning effort prominently on the main counter, including **GPT-6 ASTRA**, **GPT-6 SOL**, and **GPT-6 LUNA**. It keeps GPT-5.6 Sol, Terra, and Luna distinct, such as **TRACKING · GPT-6 SOL · HIGH**.
- Tracks recent local-task input, cached-input, output, reasoning, total, and last-response token counts. Cloud task token totals and cloud model attribution are not exposed by the allowance reader.
- Checks all 48 tracked session files every 500 ms for changes; new sessions in today’s folder are detected on the same watcher. Automatic two-second polling handles fallback reads; no polling interval setting is needed.
- Shows timestamped model and reasoning-effort changes on the detailed Hourly chart with thin, subtle amber model markers and thin, subtle dashed-coral effort markers.
- Shows the active or selected model and reasoning effort as a large, simplified **Hourly** Statistics header label such as **SOL · HIGH**; aggregate Daily and Weekly views omit context because it can change within an interval.
- Keeps Statistics focused on **Hourly** (the default; point anywhere and mouse-wheel zoom from one minute through all retained history), **Daily**, and **Weekly** views. Hourly zoom is anchored to the period beneath the cursor instead of always snapping back to the latest data, and right-button dragging pans left or right through retained history.
- Displays the most constrained allowance directly in the notification-area tray icon, so the number is useful without hovering; the tooltip identifies both windows.
- Shows a custom in-app tray milestone popup for milestones and resets, plus a Windows notification-area alert when the 5-hour limit resets.
- Polls local usage automatically every two seconds; every automatic read refreshes usage, rate, and ETA together, while **Refresh now** reads immediately outside that schedule.
- Supports Used or Remaining display mode, always-on-top behavior, optional Start with Windows behavior, optional custom milestone chime, trigger percentage, and popup duration.
- Keeps minute-level usage history in the zoomable **Hourly** view, plus stock-chart-style **Daily** and **Weekly** intervals with reset-aware 5-hour/weekly totals, pace, and token activity. The token pane keeps activity bars and overlays a clearly labeled tokens/min trend line; Daily and Weekly usage and pace bars include thin trend lines with circular points across adjacent recorded intervals.
- Opens Statistics as a fullscreen view with a responsive, edge-to-edge chart canvas.
- Keeps matching 5-hour and weekly cards side by side and updates those cards when an Hourly, Daily, or Weekly point is clicked, dragged across, or selected with the mouse wheel.
- Provides continuous 5-hour and weekly usage bars in separate lanes, overlays 5-hour and weekly pace in one pane with separate color-coded Y-axes, fixes weekly pace at 0–100 pts/hr while 5-hour pace scales independently, packs active sessions together by removing idle time from the Hourly x-axis, and keeps pace paths broken at every session boundary so no false connecting lines are drawn.

## Quick start on Windows

The app shows a custom tray-area popup when fresh telemetry confirms a 5-hour or weekly reset while it is running, and a Windows notification-area alert for 5-hour resets. Reset popups follow Used/Remaining, popup duration, and sound settings. A reset is reported when Codex writes the new allowance window, not simply when a countdown reaches zero; startup establishes a quiet baseline.

1. Download `CodexUsageCounter.exe` from the [latest release](../../releases/latest).
2. Run it. The app starts in the notification area and opens its counter window.
3. Use **Settings** to choose Used or Remaining, enable or disable Start with Windows, and adjust milestone behavior.
4. To start it with Windows, run `install-startup.ps1` from the downloaded package, or use the packaged app path when prompted.

The executable is self-contained and does not require Python to be installed.

## Screenshots

### Counter window

![Codex Usage Counter showing the tracked model and effort above separate 5-hour and weekly allowance cards, rates, ETAs, and token activity](screenshots/counter.png)

### Statistics view

![Codex Usage Counter Hourly Statistics showing the prominent model and effort context, continuous 5-hour and weekly usage, pace lines, and token activity](screenshots/statistics.png)

## How the data is read

The counter launches a hidden `codex app-server` for each account poll so Codex reads the selected profile’s current sign-in and uses the documented [`account/rateLimits/read`](https://learn.chatgpt.com/docs/app-server#6-rate-limits-chatgpt) method. It reads account allowances every 15 seconds independently of local session activity. This allows 5-hour and weekly percentages, history, pace, and reset countdowns to keep updating while you work in a cloud environment. The counter must be running and online to collect samples; it does not backfill the period when it was closed.

The Codex executable is discovered on PATH (`codex.exe` on Windows), with `%LOCALAPPDATA%\OpenAI\Codex\bin\codex.exe` as an additional Windows location. If it is missing, install Codex CLI and sign in to the same ChatGPT account/profile. The packaged counter still needs no Python installation. The counter uses Codex's existing sign-in and requires no OpenAI API key. It sends only initialization and usage-read requests, never starts an agent turn, and never redeems a reset or changes your plan.

The prepaid balance is displayed only in the main window and is never saved to history or settings. Account reads run on their own background thread, with request timeouts and capped retry backoff. **Refresh now** also requests a fresh account reading. Connection or sign-in failures are displayed in the footer and preserve the last successful account timestamp; newer local telemetry can take over. Failed requests do not make cached percentages appear fresh.

`ACCOUNT · LOCAL + CLOUD` identifies account tracking when no recent local task metadata is available. Model and token values are explicitly local-only and disappear after 30 seconds without local allowance telemetry. They must not be interpreted as the active cloud task's model or token totals. Account polling records observations while the counter is running, including unchanged allowances during idle time.

The local fallback reads aggregate `rate_limits` and `token_count` events, plus model and reasoning-effort metadata, from JSONL files under the selected Codex home:

```text
<selected Codex home>\sessions
```

The session source is selected in this order: an explicit `codex_home` path in `settings.json`, then an existing `%USERPROFILE%\.codex-chatgpt` directory, then `CODEX_HOME`, and finally `%USERPROFILE%\.codex`. With your two-profile setup, this means the counter follows the ChatGPT instance by default instead of the DeepSeek instance. A configured path is used as-is even when it is missing, so a missing explicit path reports no telemetry instead of silently reading a different profile's sessions. Set `codex_home` to `%USERPROFILE%\.codex` if you intentionally want to monitor the DeepSeek profile.

Statistics history is kept per source so DeepSeek and ChatGPT samples cannot mix. The canonical default `%USERPROFILE%\.codex` source keeps using the existing `usage_history.json` (preserved, never migrated or deleted); every other source stores its samples in a separate `usage_history-<digest>.json` named by a hash of the resolved, case-normalized home path. Settings remain global.

The reader uses the `codex` rate-limit bucket when telemetry provides a bucket ID and identifies allowance windows by their reported duration: 300 minutes for the 5-hour limit and 10,080 minutes for the weekly limit. It does not assume `primary` always means weekly, so both windows remain correct if their field positions change. Historical weekly samples remain available; the 5-hour history begins when Codex first reports that window and is not fabricated for earlier periods.

The counter does not read `auth.json`, API keys, cookies, browser profiles, or store conversation content. Codex itself manages authentication inside its child process using the selected profile. The child's inherited `OPENAI_API_KEY` is removed so the account request uses ChatGPT sign-in. Raw app-server errors are not logged or displayed. The only extra local session context retained is a short model identifier and reasoning-effort value. A new local model event never makes old usage percentages appear fresh. Token-to-percentage statistics remain observed relationships, not fixed conversions: concurrent local/cloud tasks, caching, and reporting delays affect them. The dashboard link opens the official usage page. If account access is unavailable, local fallback can remain stale until Codex writes a new allowance event.

If the app closes unexpectedly, `%APPDATA%\CodexUsageCounter\errors.log` records Python callback and worker tracebacks plus native fault traces where available. The log does not record conversation text or credentials.

Closing the window hides it to the tray. Use the tray menu’s **Quit** command to exit.

## Run from source

```powershell
python .\codex_usage_counter.py
```

The source app uses Python’s built-in Tk interface and Windows APIs for the tray icon. It has no third-party runtime dependency.

Statistics fits its charts to the available screen space, including at 175% Windows display scaling. On shorter screens, a vertical scrollbar keeps every chart accessible. The Hourly mouse wheel still zooms the timeline; Shift + mouse wheel scrolls vertically. Daily and Weekly use the mouse wheel for vertical scrolling.

Run the synthetic telemetry regression tests with `python -m unittest -v`. These cover model labels, invalid telemetry, swapped allowance windows, and session discovery. Discovery retains only the 48 newest candidates and skips files that disappear mid-scan. Frequent reads reuse candidates and check today/yesterday folders; full recursive discovery runs every 30 seconds. Newer downward quota corrections are accepted instead of being permanently clamped to a prior maximum. Unchanged or hidden Statistics views and a hidden main canvas avoid unnecessary redraws. Stale telemetry removes the numeric tray icon and labels the tooltip STALE.

Pace estimates use a rolling 45-minute regression, measured in percentage points per hour. The same samples produce the same pace across chart ranges. Each allowance collects a new trend after its reset, a downward correction, or a gap longer than ten minutes. At least two readings spanning one minute are required. A fully idle window reports zero. ETA projects the remaining allowance at that pace; `after reset` means the allowance resets before the projected limit, and `awaiting reset` means the reported reset has passed and a fresh allowance reading is needed. Historical estimates use the sample time. These are recent-trend estimates, not a guarantee of future usage.

## Build a standalone executable

From the project directory:

```powershell
python -m pip install pyinstaller
.\build.ps1
```

The build script regenerates the numeric tray icon set in `assets\taskbar` and creates `dist\CodexUsageCounter.exe` with PyInstaller. Pass `-SkipAssetGeneration` to reuse the existing approved icons and sounds instead of regenerating them.

Before PyInstaller runs, `build.ps1` invokes `scripts\prepare_tk_data.py`. Python 3.14 on Windows ships Tcl/Tk as zip archives that PyInstaller's hooks cannot collect; the helper stages those libraries and the build adds `_tcl_data`/`_tk_data` so the frozen app can start. On normal (unzipped) Tcl/Tk installs the helper reports `zip_based: false` and the standard hooks are used; if staging fails the build stops rather than publishing a stale executable.

## Start with Windows

After building, run:

```powershell
.\install-startup.ps1
```

Use `-Remove` to remove the current-user Startup shortcut.

## Other Windows tools

- [Presence](https://github.com/remriel/presence-windows): local-network device discovery and arrival/departure monitoring.
- [Ovo Timer](https://github.com/remriel/ovo-timer-android): an interactive countdown timer for Windows and Android.

<a href="https://buymeacoffee.com/remriel"><img src="https://cdn.buymeacoffee.com/buttons/v2/default-yellow.png" alt="Buy me a coffee" width="110"></a>

Credits ETA uses the numeric prepaid balance history for the selected profile and reports time until that balance reaches zero. It measures credits/hour, independently of allowance resets. Top-ups, missing balance readings, and stale gaps restart collection. `No burn` means no decrease was observed in the recent window; `Collecting` means there is not enough history. Numeric balances are stored locally in the existing profile-specific history file; old history remains compatible. Unlimited and unavailable balances do not produce a numeric forecast.
