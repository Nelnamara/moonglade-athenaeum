"""Moonglade on a Mac (2026-12-11): what stopped a plain start there, held fixed.

  * Moonglade.command is in git as an executable file with LF endings. This checkout (copied from
    a PC) has core.filemode off, so git first recorded it as not executable and a double-click
    could not have opened it; nothing but the index mode says so, which is why it is read here;
  * the launcher switches to the app's own .venv, names a way to install that works on a Python
    that refuses pip, asks in a message box, and says which Python is too old;
  * the default port is not 5000, which macOS's AirPlay Receiver holds, and a taken port's
    message gives this system's commands;
  * a library folder saved on Windows stops the start instead of opening a new, empty one;
  * the Mirror's Connect looks where a Mac keeps browser profiles, ffmpeg is found without a
    Terminal's PATH, and the Windows-only Desktop shortcut is neither offered nor tried.
"""
import ast
import os
import runpy
import subprocess
import sys
import types

import pytest

from moonglade import deps, gallery, mac, media_tools, mirror, paths, settings
from moonglade import setup as mg_setup
from tests.conftest import REPO_ROOT, login_test_client, stub_code_module, with_csrf

STARTER = REPO_ROOT / "Moonglade.command"
LAUNCHER = REPO_ROOT / "Moonglade Launcher.pyw"


def _git(*args):
    done = subprocess.run(["git", "-C", str(REPO_ROOT)] + list(args), capture_output=True, text=True)
    if done.returncode != 0:
        pytest.skip("not a git checkout")
    return done.stdout


# ---- Moonglade.command -------------------------------------------------------------------------

def test_the_starter_is_executable_in_git_with_unix_line_endings():
    assert _git("ls-files", "-s", "--", "Moonglade.command").startswith("100755 ")
    assert _git("check-attr", "eol", "--", "Moonglade.command").strip().endswith("eol: lf")
    raw = STARTER.read_bytes()
    assert raw.startswith(b"#!/bin/bash\n") and b"\r" not in raw
    raw.decode("ascii")


@pytest.mark.skipif(sys.platform == "win32", reason="bash")
def test_the_starter_parses():
    assert subprocess.run(["bash", "-n", str(STARTER)]).returncode == 0


def test_the_starter_asks_for_the_python_the_launcher_asks_for_and_never_apples_own():
    text = STARTER.read_text(encoding="ascii")
    assert "sys.version_info < (3, 10)" in text
    assert "sys.version_info < (3, 10)" in LAUNCHER.read_text(encoding="utf-8")
    assert '[ "$dir" != "/usr/bin" ]' in text
    assert "start_new_session=True" in text      # closing the window never stops Moonglade
    assert deps.VENV_DIRNAME + "/bin/python" in text


# ---- the launcher ------------------------------------------------------------------------------

@pytest.fixture
def launch(monkeypatch, tmp_path):
    """Run the launcher as far as its stop, as a Mac, with the boxes it shows kept."""
    def _launch(lacking=("flask",), managed=True, answer="", pip=(0, "")):
        run = types.SimpleNamespace(boxes=[], installs=[], started=[], exit=None)
        left = [list(lacking), [] if pip[0] == 0 else list(lacking)]
        monkeypatch.setattr(sys, "platform", "darwin")
        monkeypatch.setattr(sys, "path", list(sys.path))
        monkeypatch.setattr(mac, "dialog", lambda text, buttons=("OK",), icon="caution":
                            run.boxes.append((text, tuple(buttons))) or answer)
        monkeypatch.setattr(deps, "externally_managed", lambda: managed)
        monkeypatch.setattr(deps, "missing", lambda path: left.pop(0) if len(left) > 1 else left[0])
        monkeypatch.setattr(deps, "install", lambda req, log: run.installs.append(req) or pip)
        monkeypatch.setattr(subprocess, "Popen", lambda cmd, **kw: run.started.append(cmd)
                            or types.SimpleNamespace(wait=lambda: 0))
        monkeypatch.setattr("webbrowser.open", lambda url: None)
        monkeypatch.setattr("urllib.request.urlopen", lambda *a, **k: (_ for _ in ()).throw(
            OSError("refused")))
        monkeypatch.setattr("threading.Thread", lambda *a, **k: types.SimpleNamespace(
            start=lambda: None))
        stub_code_module(monkeypatch, "setup", types.SimpleNamespace(
            peek_server=lambda: {"port": 5057},
            prepare=lambda kind: types.SimpleNamespace(summary=lambda: "", write_log=lambda: None)))
        monkeypatch.chdir(tmp_path)
        try:
            runpy.run_path(str(LAUNCHER), run_name="__main__")
        except SystemExit as e:
            run.exit = e.code
        return run
    return _launch


def test_a_python_that_takes_no_packages_is_sent_to_the_starter(launch):
    run = launch()
    (text, buttons), = run.boxes
    assert "Double-click Moonglade.command" in text and "flask" in text
    assert buttons == ("OK",) and run.installs == [] and run.started == [] and run.exit == 1


def test_any_other_python_is_asked_about_and_installed_on_install(launch):
    run = launch(managed=False, answer="Install")
    assert run.boxes[0][1] == ("Not Now", "Install")
    assert len(run.installs) == 1 and len(run.started) == 1 and run.exit is None


def test_not_now_or_no_box_installs_nothing(launch):
    run = launch(managed=False, answer="Not Now")
    assert run.installs == [] and run.started == [] and run.exit == 1
    assert len(run.boxes) == 2          # the question, then what to run by hand


def test_it_switches_to_the_apps_own_environment_once(monkeypatch, tmp_path):
    class Switched(Exception):
        pass

    asked = []

    def execv(exe, argv):
        asked.append((exe, argv, os.environ.get("MOONGLADE_VENV")))
        raise Switched
    monkeypatch.delenv("MOONGLADE_VENV")
    monkeypatch.setattr(sys, "path", list(sys.path))
    monkeypatch.setattr(deps, "in_venv", lambda: False)
    monkeypatch.setattr(deps, "venv_python", lambda root: "/app/.venv/bin/python")
    monkeypatch.setattr(os, "execv", execv)
    monkeypatch.chdir(tmp_path)
    with pytest.raises(Switched):
        runpy.run_path(str(LAUNCHER), run_name="__main__")
    (exe, argv, mark), = asked
    assert exe == argv[0] == "/app/.venv/bin/python" and argv[1] == str(LAUNCHER) and mark == "1"


@pytest.mark.skipif(sys.platform == "win32", reason="a Windows .venv has no bin folder")
def test_the_environment_counts_only_while_its_python_is_there(tmp_path, monkeypatch):
    assert deps.venv_python(tmp_path) == ""
    exe = tmp_path / ".venv" / "bin" / "python"
    exe.parent.mkdir(parents=True)
    exe.symlink_to(tmp_path / "gone")           # what a Homebrew upgrade leaves
    assert deps.venv_python(tmp_path) == ""
    exe.unlink()
    exe.symlink_to(sys.executable)
    assert deps.venv_python(tmp_path) == str(exe)
    monkeypatch.setattr(sys, "platform", "win32")
    assert deps.venv_python(tmp_path) == ""


def test_the_command_to_paste_makes_an_environment_where_pip_is_refused(monkeypatch):
    monkeypatch.setattr(sys, "platform", "darwin")
    monkeypatch.setattr(sys, "executable", "/opt/homebrew/bin/python3")
    monkeypatch.setattr(deps, "externally_managed", lambda: True)
    make, install = deps.manual_command("/My Apps/Moonglade/requirements.txt").split("\n")
    assert make == "/opt/homebrew/bin/python3 -m venv '/My Apps/Moonglade/.venv'"
    assert install == ("'/My Apps/Moonglade/.venv/bin/python' -m pip install -r "
                       "'/My Apps/Moonglade/requirements.txt'")


def test_externally_managed_reads_the_marker_and_never_inside_an_environment(tmp_path, monkeypatch):
    monkeypatch.setattr("sysconfig.get_path", lambda name: str(tmp_path))
    monkeypatch.setattr(deps, "in_venv", lambda: False)
    assert deps.externally_managed() is False
    (tmp_path / "EXTERNALLY-MANAGED").write_text("x")
    assert deps.externally_managed() is True
    monkeypatch.setattr(deps, "in_venv", lambda: True)
    assert deps.externally_managed() is False


# ---- the message box ---------------------------------------------------------------------------

def test_the_boxs_words_are_arguments_never_part_of_the_script(monkeypatch):
    # conftest stands in for dialog() all session; the real one is read from the source here
    ns = runpy.run_path(str(REPO_ROOT / "moonglade" / "mac.py"))
    ran = []
    monkeypatch.setattr(subprocess, "run", lambda cmd, **kw: ran.append(cmd)
                        or types.SimpleNamespace(returncode=0, stdout="Install\n"))
    nasty = '" & (do shell script "rm -rf ~") & "'
    assert ns["dialog"](nasty, ("Not Now", "Install")) == "Install"
    (cmd,) = ran
    assert cmd[:2] == ["/usr/bin/osascript", "-e"] and nasty not in cmd[2]
    assert cmd[3:] == [nasty, "Moonglade Athenaeum", "Not Now", "Install"]
    monkeypatch.setattr(subprocess, "run", lambda *a, **k: (_ for _ in ()).throw(OSError("none")))
    assert ns["dialog"]("x") == ""


def test_mac_imports_only_the_standard_library():
    tree = ast.parse((REPO_ROOT / "moonglade" / "mac.py").read_text(encoding="utf-8"))
    named = {a.name.split(".")[0] for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names}
    named |= {(n.module or "").split(".")[0] for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)}
    assert named <= set(sys.stdlib_module_names)


# ---- the port ----------------------------------------------------------------------------------

def test_the_default_port_avoids_airplays_on_a_mac(monkeypatch):
    path = str(REPO_ROOT / "moonglade" / "settings.py")
    for system, port in (("darwin", 5057), ("win32", 5000), ("linux", 5000)):
        with monkeypatch.context() as m:
            m.setattr(sys, "platform", system)
            assert runpy.run_path(path)["DEFAULT_PORT"] == port


@pytest.mark.parametrize("system, has, hasnt", [
    ("darwin", ("AirPlay Receiver", "lsof -nP -iTCP:5000"), ("netstat", "taskkill", "Windows")),
    ("linux", ("lsof -nP -iTCP:5000",), ("AirPlay", "netstat", "Windows")),
    ("win32", ("netstat -ano", "taskkill", "--allow-port-reuse"), ("lsof", "AirPlay")),
])
@pytest.mark.parametrize("supervised", [True, False])
def test_a_taken_port_is_explained_for_this_system(system, has, hasnt, supervised, monkeypatch, capsys):
    monkeypatch.setattr(sys, "platform", system)
    monkeypatch.setattr(gallery, "_supervised", lambda: supervised)
    gallery._say_port_refused("other", 5000)
    said = capsys.readouterr().err
    assert "Refusing to start: something else is listening on port 5000." in said
    assert all(w in said for w in has) and not any(w in said for w in hasnt), said


def test_the_launcher_shows_the_whole_port_message():
    ns = {}
    src = LAUNCHER.read_text(encoding="utf-8")
    fn = next(n for n in ast.parse(src).body if getattr(n, "name", "") == "_why_it_stopped")
    log = paths.logs_dir() / "serve.log"
    log.parent.mkdir(parents=True, exist_ok=True)
    log.write_text("[launcher] server pid 1 started\n\nRefusing to start: something else is listening "
                   "on port 5000.\n\n  On a Mac this is AirPlay.\n  Find it: lsof\n  Or a port.\n"
                   "[launcher] server pid 1 ended\n", encoding="utf-8")
    ns.update(_serve_log=log, SERVE_LOG_SHOWN="local/logs/serve.log")
    exec(compile(ast.Module([fn], []), "launcher", "exec"), ns)
    text = ns["_why_it_stopped"](2)
    assert text.startswith("Refusing to start: something else") and text.endswith("Or a port.")
    assert "AirPlay" in text and "[launcher]" not in text


# ---- a library folder saved on Windows ---------------------------------------------------------

@pytest.mark.parametrize("stored", ["D:\\Photos\\pixai_backup", "d:/Photos", "\\\\nas\\share\\lib"])
def test_a_windows_library_stops_the_start_by_name(stored, monkeypatch):
    monkeypatch.setattr(sys, "platform", "darwin")
    settings.set_values(library_dir=stored)
    with pytest.raises(mg_setup.MoveStopped) as stop:
        mg_setup.prepare("server")
    assert stored in str(stop.value) and "Windows path" in str(stop.value)
    assert str(settings.library_path("/elsewhere")).endswith("elsewhere")     # --out still works


def test_windows_takes_its_own_path_and_a_mac_takes_a_macs(monkeypatch, tmp_path):
    settings.set_values(library_dir="D:\\Photos")
    monkeypatch.setattr(sys, "platform", "win32")
    settings.library_path()                                                   # no refusal
    monkeypatch.setattr(sys, "platform", "darwin")
    settings.set_values(library_dir=str(tmp_path))
    assert settings.library_path() == tmp_path


# ---- features that were Windows-only -----------------------------------------------------------

def test_connect_looks_where_each_system_keeps_browser_profiles(monkeypatch, tmp_path):
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.delenv("XDG_CONFIG_HOME", raising=False)
    seen = []
    monkeypatch.setattr(mirror, "_pick_pixai_token", lambda entries: seen.append(1) or "")
    support = tmp_path / "Library" / "Application Support"
    for rel in ("Google/Chrome/Default", "Microsoft Edge/Profile 1",
                "BraveSoftware/Brave-Browser/Default"):
        (support / rel / "Local Storage" / "leveldb").mkdir(parents=True)
    monkeypatch.setattr(os.path, "expanduser", lambda p: p.replace("~", str(tmp_path), 1))
    monkeypatch.setattr(sys, "platform", "darwin")
    assert mirror.read_browser_jwt() == "" and len(seen) == 3
    monkeypatch.setattr(sys, "platform", "win32")
    monkeypatch.setenv("LOCALAPPDATA", "C:\\L")
    assert mirror._browser_roots()["chrome"].endswith(r"Google\Chrome\User Data")


def test_ffmpeg_is_found_where_homebrew_puts_it(monkeypatch, tmp_path):
    monkeypatch.setattr(media_tools, "_TOOL_PATHS", {})
    monkeypatch.setattr(sys, "platform", "darwin")
    monkeypatch.setattr("shutil.which", lambda name, path=None:
                        "/opt/homebrew/bin/" + name if path and "/opt/homebrew/bin" in path else None)
    assert media_tools._tool_path("ffmpeg") == "/opt/homebrew/bin/ffmpeg"


def test_the_desktop_shortcut_is_offered_and_made_on_windows_only(monkeypatch, tmp_path):
    from moonglade import branding
    made = []
    monkeypatch.setattr(branding, "make_launcher_shortcut", lambda out, mark: made.append(mark))
    cli = login_test_client(gallery.create_app(tmp_path))
    monkeypatch.setattr(sys, "platform", "darwin")
    assert cli.get("/api/branding").get_json()["launcher_shortcut"] is False
    r = cli.post("/api/branding/shortcut", json=with_csrf(cli, {}))
    assert r.status_code == 400 and "Windows only" in r.get_json()["error"] and made == []
