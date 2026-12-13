#!/bin/bash
# Moonglade Athenaeum, on a Mac: double-click this file to start it.
#
# The first time, it finds Python 3.10 or newer, makes Moonglade its own Python environment (the
# .venv folder beside this file, so nothing is installed into your Mac's Python) and puts the
# packages Moonglade needs in it. After that it only starts Moonglade, which opens in your
# browser and keeps running when this window is closed. Stop it from its Control Panel.
#
# Plain bash, for the bash 3.2 every Mac has. Keep the line endings LF and the file executable.

cd "$(dirname "$0")" || exit 1

VENV_PY=".venv/bin/python"
PYTHON_PAGE="https://www.python.org/downloads/macos/"

say() { printf '%s\n' "$*"; }

fail() {
  say ""
  say "$@"
  say ""
  say "Moonglade did not start."
  exit 1
}

# Python 3.10 or newer, with the two parts an environment is made from.
good_python() {
  "$1" -c 'import sys, venv, ensurepip; sys.exit(sys.version_info < (3, 10))' >/dev/null 2>&1
}

# The Mac's own /usr/bin/python3 is never tried: it is too old, and on a Mac without Apple's
# developer tools just running it opens an install window.
find_python() {
  local dir name
  while IFS= read -r dir; do
    [ -n "$dir" ] && [ "$dir" != "/usr/bin" ] || continue
    for name in python3 python3.15 python3.14 python3.13 python3.12 python3.11 python3.10; do
      if [ -x "$dir/$name" ] && good_python "$dir/$name"; then
        say "$dir/$name"
        return 0
      fi
    done
  done <<LIST
/opt/homebrew/bin
/usr/local/bin
/Library/Frameworks/Python.framework/Versions/Current/bin
$(printf '%s' "$PATH" | tr ':' '\n')
LIST
  return 1
}

if [ ! -f "Moonglade Launcher.pyw" ]; then
  fail "Moonglade Launcher.pyw isn't beside this file. Keep Moonglade.command in Moonglade's own folder."
fi

if ! good_python "$VENV_PY"; then
  PY="$(find_python)"
  if [ -z "$PY" ]; then
    say "Moonglade needs Python 3.10 or newer, and this Mac has none."
    say "Opening python.org. Download the macOS installer, run it, then double-click this file again."
    open "$PYTHON_PAGE" >/dev/null 2>&1
    fail "(With Homebrew: brew install python)"
  fi
  say "Setting Moonglade up with $PY. This happens once."
  "$PY" -m venv --clear .venv || fail "Making Moonglade's Python environment (.venv) didn't work. The lines above say why."
fi

if ! "$VENV_PY" -c 'import sys; from moonglade import deps, paths; sys.exit(bool(deps.missing(paths.requirements_path())))'; then
  say "Installing the packages Moonglade needs. This can take a minute or two."
  "$VENV_PY" -m pip install --disable-pip-version-check -r requirements.txt \
    || fail "Installing the packages didn't work. The lines above say why; check your connection and try again."
fi

# In a session of its own, so closing this window never stops it. What goes wrong from here on is
# shown in a message box and written to local/logs/serve.log.
"$VENV_PY" -c 'import subprocess, sys
quiet = subprocess.DEVNULL
subprocess.Popen([sys.executable, "Moonglade Launcher.pyw"], start_new_session=True,
                 stdin=quiet, stdout=quiet, stderr=quiet)' || fail "Moonglade Launcher couldn't be started."

say ""
say "Moonglade is starting. It opens in your browser in a moment."
say "You can close this window."
