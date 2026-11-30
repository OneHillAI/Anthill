# Spec: A failed start-up is visible, not a silent error and a blank window

Status: implemented. Lane: `pillar:platform`. Follow-up of #376 and #377 (the engine start-up race in Anthill Beta rc.2).

## Problem

When the backend sidecar crashed in start-up, nothing said why. `anthill/desktop.py` printed `PORT=<n>` before
the server had started, so the desktop shell took the port as good, the sidecar then died while the app's
start-up ran, and the shell polled the dead port for the whole 120 second health timeout. The window stayed
blank and dark for those two minutes and then showed only "backend did not start responding to HTTP requests
within the health timeout", with no cause. Separately, the background thread that sets up the local engine
(Ollama) swallowed every exception without a trace, so a failed set-up could not be seen.

## Requirements

- The backend prints `PORT=<n>` on stdout only after the server has really started (the app's start-up has
  run and the port is bound), never before. It is still exactly one `PORT=<n>` line, so the shell contract is
  unchanged.
- If start-up fails (the app cannot be loaded, its start-up raises, the port cannot be bound, or the key check
  refuses), the backend prints no `PORT=` line, writes one plain line to stderr,
  `anthill-server: start-up failed: <Type>: <message>`, and exits with a non-zero status.
- Outside the desktop shell (no `ANTHILL_NO_BROWSER`) the browser opens only after start-up succeeded. The
  port choice, `ANTHILL_PORT`, the parent watchdog and the bind address are unchanged.
- The engine set-up thread never ends silently: a raised exception is logged with its traceback and one plain
  line goes to stderr. The thread still ends by itself and never stops the app.
- A start-up that hangs is cut off: if the server has not started within 300 seconds (override: the
  environment variable `ANTHILL_STARTUP_TIMEOUT_SECS`, a whole number of seconds; empty, text, zero or negative
  values are ignored), the process prints `anthill-server: start-up did not finish within <n> s` to stderr
  and exits with status 1. Once the server has started, or start-up has ended any other way, the watch ends.
- The desktop shell (Rust) is unchanged. Because the sidecar now ends before it prints `PORT=`, the shell's
  existing "sidecar exited before serving" error appears at once instead of after the 120 second health
  timeout, and the cause line is in the shell's log (the sidecar's stderr is already forwarded there). Showing
  the cause inside the error window is a separate, later change to the shell.

## Acceptance

- Tests (`tests/test_desktop_startup_failure.py`, model-free): a raised exception in the engine thread is logged
  with its traceback and printed as one line, and nothing escapes the thread; `_serve` calls its on-started hook
  only after the app's start-up ran; a failing app start-up, a port that cannot be bound and an app that cannot
  be imported each print the one cause line, never call the hook and exit with status 1; `main()` prints exactly
  one `PORT=<n>` line, and only once the server is serving, prints none when start-up fails or the key is
  missing, and opens the browser (non-shell launch only) after start-up.
- The watchdog: an environment value is read as a whole number of seconds and bad values fall back to 300; a
  watch whose server never starts reports the line and gives up; a watch whose server has started does
  nothing; `_serve` always stands the watch down, however start-up ends.
