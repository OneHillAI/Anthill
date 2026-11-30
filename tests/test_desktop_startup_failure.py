"""A failed start-up is visible: the engine thread logs its error, and ``PORT=<n>`` is printed only once
the server really serves (never before), so a start-up crash gives a plain cause line, no ``PORT=`` and a
non-zero exit instead of a dead process the shell waits on for two minutes. Model-free and deterministic."""

import contextlib
import logging
import socket
import sys

import pytest
from starlette.applications import Starlette

from anthill import desktop

# -- the engine thread never swallows an error -------------------------------------------------------


def test_engine_thread_logs_a_failed_set_up_and_ends_quietly(monkeypatch, caplog, capsys):
    import anthill.inference.ollama as ollama_mod

    def _boom():
        raise RuntimeError("engine download failed")

    monkeypatch.setattr(ollama_mod, "find_ollama_bin", _boom)
    unhandled: list[object] = []
    monkeypatch.setattr(desktop.threading, "excepthook", unhandled.append)
    started: list[object] = []
    real_thread = desktop.threading.Thread

    class _Recording(real_thread):  # type: ignore[misc, valid-type]
        def start(self):
            started.append(self)
            super().start()

    monkeypatch.setattr(desktop.threading, "Thread", _Recording)
    with caplog.at_level(logging.ERROR, logger="anthill.desktop"):
        desktop._ensure_engine_async()
        started[0].join()  # type: ignore[attr-defined]
    logged = [r for r in caplog.records if r.name == "anthill.desktop"]
    assert [r.getMessage() for r in logged] == ["engine set-up failed"]
    assert logged[0].exc_info and isinstance(
        logged[0].exc_info[1], RuntimeError
    )  # with its traceback
    assert (
        "anthill-server: engine set-up failed: RuntimeError: engine download failed"
        in capsys.readouterr().err
    )
    assert unhandled == []  # the thread ended by itself; nothing escaped it


# -- PORT= only after the server really serves ---------------------------------------------------------


def _starlette(events: list[str], *, fail_with: str = ""):
    @contextlib.asynccontextmanager
    async def lifespan(_app):
        if fail_with:
            raise RuntimeError(fail_with)
        events.append("lifespan-start-up")
        yield

    return Starlette(lifespan=lifespan)


def test_serve_calls_on_started_only_after_the_apps_start_up(monkeypatch):
    import uvicorn

    events: list[str] = []

    async def no_serving(
        self,
    ):  # end the real server right after start-up, so it shuts down cleanly
        events.append("serving")

    monkeypatch.setattr(uvicorn.Server, "main_loop", no_serving)
    desktop._serve(
        _starlette(events), 0, lambda: events.append("announce")
    )  # port 0: the OS picks one
    assert events == ["lifespan-start-up", "announce", "serving"]


def test_a_failed_app_start_up_prints_the_cause_and_never_announces(capsys):
    events: list[str] = []
    with pytest.raises(SystemExit) as stopped:
        desktop._serve(
            _starlette(events, fail_with="database is locked"), 0, lambda: events.append("announce")
        )
    assert stopped.value.code == 1
    assert events == []  # on_started never ran
    err_lines = capsys.readouterr().err.splitlines()
    assert "anthill-server: start-up failed: RuntimeError: database is locked" in err_lines


def test_a_port_that_cannot_be_bound_prints_the_cause_and_never_announces(capsys):
    events: list[str] = []
    with socket.socket() as taken:
        taken.bind((desktop.HOST, 0))
        taken.listen()
        with pytest.raises(SystemExit) as stopped:
            desktop._serve(
                _starlette(events), int(taken.getsockname()[1]), lambda: events.append("announce")
            )
    assert stopped.value.code == 1
    assert "announce" not in events
    cause = [
        x
        for x in capsys.readouterr().err.splitlines()
        if x.startswith("anthill-server: start-up failed:")
    ]
    assert len(cause) == 1 and "bind" in cause[0]


def test_an_app_that_cannot_be_imported_prints_the_cause(capsys):
    with pytest.raises(SystemExit) as stopped:
        desktop._serve("anthill_no_such_module:app", 0, lambda: None)
    assert stopped.value.code == 1
    cause = [
        x
        for x in capsys.readouterr().err.splitlines()
        if x.startswith("anthill-server: start-up failed:")
    ]
    assert len(cause) == 1 and "anthill_no_such_module" in cause[0]


# -- main(): the order of things ------------------------------------------------------------------------


def _wire_main(monkeypatch, *, sidecar: bool):
    """Fake everything main() touches except its own ordering. Returns the log of what happened."""
    log: list[str] = []
    monkeypatch.setattr(sys, "argv", ["anthill"])
    monkeypatch.setenv("ANTHILL_NO_BROWSER", "1" if sidecar else "")
    monkeypatch.setattr(desktop, "_resolve_port", lambda: 8124)
    monkeypatch.setattr(desktop, "configure_env", lambda: log.append("configure_env"))
    monkeypatch.setattr(desktop, "ensure_key_or_exit", lambda: log.append("ensure_key"))
    monkeypatch.setattr(desktop, "_ensure_engine_async", lambda: log.append("engine"))
    monkeypatch.setattr(desktop, "_exit_when_orphaned", lambda: log.append("watchdog"))
    monkeypatch.setattr(desktop, "_open_when_up", lambda url: log.append(f"browser {url}"))
    return log


@pytest.mark.parametrize("sidecar", [True, False])
def test_main_prints_port_once_and_only_after_start_up(monkeypatch, capsys, sidecar):
    log = _wire_main(monkeypatch, sidecar=sidecar)

    def fake_serve(app, port, on_started):
        assert (app, port) == ("anthill.web.app:app", 8124)
        assert capsys.readouterr().out == ""  # nothing on stdout while the server is still starting
        log.append("serving")
        on_started()  # the server is up
        log.append("done")

    monkeypatch.setattr(desktop, "_serve", fake_serve)
    desktop.main()
    assert (
        capsys.readouterr().out == "PORT=8124\n"
    )  # exactly one line, which is all the shell reads
    assert log.index("serving") > log.index("ensure_key")
    if sidecar:
        assert not any(x.startswith("browser") for x in log)  # the Tauri window is the UI
        assert "watchdog" in log
    else:
        # the browser opens after start-up succeeded, never before
        assert log.index("browser http://127.0.0.1:8124") > log.index("serving")
        assert "watchdog" not in log


@pytest.mark.parametrize("sidecar", [True, False])
def test_main_prints_no_port_and_opens_no_browser_when_start_up_fails(monkeypatch, capsys, sidecar):
    log = _wire_main(monkeypatch, sidecar=sidecar)

    def failing_serve(app, port, on_started):
        print("anthill-server: start-up failed: RuntimeError: boom", file=sys.stderr)
        raise SystemExit(1)

    monkeypatch.setattr(desktop, "_serve", failing_serve)
    with pytest.raises(SystemExit) as stopped:
        desktop.main()
    assert stopped.value.code == 1
    captured = capsys.readouterr()
    assert "PORT=" not in captured.out
    assert "start-up failed: RuntimeError: boom" in captured.err
    assert not any(x.startswith("browser") for x in log)


def test_main_stops_before_serving_when_the_key_is_missing(monkeypatch, capsys):
    log = _wire_main(monkeypatch, sidecar=True)

    def no_key():
        raise SystemExit(1)

    monkeypatch.setattr(desktop, "ensure_key_or_exit", no_key)
    monkeypatch.setattr(desktop, "_serve", lambda *a: log.append("serving"))
    with pytest.raises(SystemExit):
        desktop.main()
    assert "serving" not in log
    assert "PORT=" not in capsys.readouterr().out


# -- a start-up that hangs is cut off -------------------------------------------------------------------


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        (None, 300),
        ("", 300),
        ("45", 45),
        (" 45 ", 45),
        ("abc", 300),
        ("0", 300),
        ("-5", 300),
        ("1.5", 300),
        ("inf", 300),
    ],
)
def test_startup_timeout_comes_from_the_environment_and_ignores_bad_values(
    monkeypatch, raw, expected
):
    if raw is None:
        monkeypatch.delenv("ANTHILL_STARTUP_TIMEOUT_SECS", raising=False)
    else:
        monkeypatch.setenv("ANTHILL_STARTUP_TIMEOUT_SECS", raw)
    assert desktop._startup_timeout_secs() == expected


def test_watchdog_reports_and_gives_up_when_start_up_never_finishes(capsys):
    import threading

    gave_up: list[str] = []
    never = threading.Event()  # nothing ever sets it: the fake server never starts
    thread = desktop._watch_startup(never, 0.05, lambda: gave_up.append("exit"))
    thread.join(10)  # returns as soon as the short bound has passed
    assert not thread.is_alive()
    assert gave_up == ["exit"]
    assert (
        "anthill-server: start-up did not finish within 0.05 s"
        in capsys.readouterr().err.splitlines()
    )


def test_watchdog_does_nothing_once_the_server_has_started(capsys):
    import threading

    gave_up: list[str] = []
    up = threading.Event()
    up.set()
    thread = desktop._watch_startup(up, 3600, lambda: gave_up.append("exit"))
    thread.join(10)  # ends at once: no waiting for the bound, and no thread left behind
    assert not thread.is_alive()
    assert gave_up == []
    assert capsys.readouterr().err == ""


@pytest.mark.parametrize("fails", [False, True])
def test_serve_stands_the_watchdog_down_however_start_up_ends(monkeypatch, fails):
    import uvicorn

    seen: list[tuple[object, int]] = []
    monkeypatch.setenv("ANTHILL_STARTUP_TIMEOUT_SECS", "77")
    monkeypatch.setattr(
        desktop, "_watch_startup", lambda up, timeout, on_timeout: seen.append((up, timeout))
    )

    async def no_serving(self):
        pass

    monkeypatch.setattr(uvicorn.Server, "main_loop", no_serving)
    events: list[str] = []
    if fails:
        with pytest.raises(SystemExit):
            desktop._serve(_starlette(events, fail_with="boom"), 0, lambda: None)
    else:
        desktop._serve(_starlette(events), 0, lambda: None)
    assert len(seen) == 1 and seen[0][1] == 77
    assert seen[0][0].is_set()  # type: ignore[attr-defined]
