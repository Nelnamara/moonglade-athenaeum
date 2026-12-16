"""What Moonglade does differently on a Mac, kept in one place.

Moonglade Launcher uses this before any package is installed, so this module may import ONLY
the standard library (a test holds it to that).

  * dialog(text, buttons, ...)  a native message box, through the system's own osascript
  * TOOL_DIRS                   where Homebrew and by-hand installs put programs, for an app
                                started without a Terminal (whose PATH then lacks them)
  * looks_like_windows_path(p)  a path that only means something on Windows
"""
import re
import subprocess

TITLE = "Moonglade Athenaeum"

# Homebrew on Apple silicon, then Homebrew on Intel and most hand installs.
TOOL_DIRS = ("/opt/homebrew/bin", "/usr/local/bin")

# The words reach AppleScript as arguments, never as part of the script, so no quote or
# backslash in a path or an error message can change what it runs.
_SCRIPT = """on run argv
  set theText to item 1 of argv
  set theTitle to item 2 of argv
  set theButtons to items 3 thru -1 of argv
  activate
  set answer to display dialog theText with title theTitle buttons theButtons default button (count of theButtons) with icon %s
  return button returned of answer
end run"""

_WINDOWS_PATH = re.compile(r"^(?:[A-Za-z]:[\\/]|\\\\)")


def dialog(text, buttons=("OK",), icon="caution"):
    """Show `text` in a message box and return the label of the button pressed ("" when no box
    could be shown: no screen session, or it was dismissed). The last button is the default one.
    Never raises."""
    try:
        done = subprocess.run(
            ["/usr/bin/osascript", "-e", _SCRIPT % ("note" if icon == "note" else "caution"),
             str(text), TITLE] + [str(b) for b in buttons],
            stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
            text=True, encoding="utf-8", errors="replace")
        return (done.stdout or "").strip() if done.returncode == 0 else ""
    except Exception:                                   # noqa: BLE001 -- no box is an answer
        return ""


def looks_like_windows_path(path):
    """True for `D:\\Photos`, `D:/Photos` and `\\\\server\\share`: absolute on Windows, and a
    meaningless relative name anywhere else."""
    return bool(_WINDOWS_PATH.match(str(path or "").strip()))
