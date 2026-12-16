"""A library on a network drive: the Mac works on its own copy of the catalog.

WHY. SQLite reads a catalog 4 KB at a time and waits for each piece. On a disk that is nothing; on
a network drive every piece is a round trip. The owner's catalog (130 MB, 39,082 rows, SMB over a
cable, 2026-12-11) took 77 s to read through and one library page took five minutes, because every
read opens its own connection and starts again. The whole file copies in 12 s, and the copy
answers in 0.05 s.

WHAT. When the library is on a network drive, every process on this Mac opens a WORKING copy under
local/catalog-work/<library>/ and the changes are saved back to the library: shortly after they
stop, at least every SAVE_AT_LATEST_S while they go on, and when Moonglade stops. Only the catalog
is copied. Pictures, videos and the library's records stay where they are.

path_for(db_path) is the only question the rest of the app asks: the file to open for this
catalog. For a library on this computer's own disk it answers db_path itself, and nothing here
runs. Mac only: two Windows PCs may share one library folder and must see each other's changes at
once, which a working copy would break.

THE RULES THAT KEEP THE LIBRARY'S CATALOG SAFE
  * It is replaced whole, by one rename of a file that was written beside it, flushed, and read
    back to the same checksum. It is never written into.
  * It is replaced only while it is still the one this Mac started from (`base`). If something else
    changed it, nothing is written: Conflict says so, and the person chooses (resolve()). The
    catalog that was not chosen is kept.
  * A change is on this Mac's disk the moment it is made. A crash, a dropped drive or a failed save
    loses nothing: the next start finds the working copy ahead of the library and saves it then.
  * The catalog as it was before the last save stays here as previous.db.

NEVER open() THE WORKING COPY. Closing ANY descriptor of a file drops every POSIX lock the process
holds on it, so an innocent open/read/close would silently unlock SQLite's own connections. What
it holds is learned by os.stat and through SQLite only.
"""
import atexit
import contextlib
import hashlib
import json
import logging
import os
import shutil
import sqlite3
import sys
import threading
import time
import uuid
from pathlib import Path

try:
    import fcntl
except ImportError:                              # Windows: path_for never gets as far as a lock
    fcntl = None

from moonglade import paths as _paths

_log = logging.getLogger(__name__)

FOLDER = "catalog-work"
TICK_S = 5.0                # how often the keeper looks
SAVE_QUIET_S = 20.0         # changes stopped this long ago: save
SAVE_AT_LATEST_S = 300.0    # changes still coming: save anyway
RETRY_S = 60.0              # after a save that failed, and between looks at the library
SAY_AFTER_S = 600.0         # a save failing this long is worth telling the person
FINISH_WAIT_S = 180.0       # how long stopping waits for the last save
COPY_TRIES = 3
CHUNK = 4 << 20


class CatalogWorkError(Exception):
    """The working copy can't be made or used; str(e) is the whole sentence to show."""


class Conflict(CatalogWorkError):
    """Both the library's catalog and this Mac's working copy changed since they last agreed."""

    def __init__(self, work):
        self.work = work
        super().__init__(
            "The library's catalog was changed by another computer while this Mac still had "
            "changes to save to it. Nothing was overwritten. Start Moonglade with Moonglade "
            "Launcher to choose which one to use; the other is kept in {}.".format(work.dir))


# --- where a library lives ------------------------------------------------------------------

def is_network(folder):
    """Is `folder` on a drive that is not this Mac's own? False when that can't be told."""
    if sys.platform != "darwin":
        return False
    import ctypes

    class _Statfs(ctypes.Structure):             # struct statfs, 64-bit inodes (sys/mount.h)
        _fields_ = ([("bsize", ctypes.c_uint32), ("iosize", ctypes.c_int32)]
                    + [(n, ctypes.c_uint64) for n in ("blocks", "bfree", "bavail", "files", "ffree")]
                    + [("fsid", ctypes.c_int32 * 2)]
                    + [(n, ctypes.c_uint32) for n in ("owner", "type", "flags", "subtype")]
                    + [("typename", ctypes.c_char * 16), ("on", ctypes.c_char * 1024),
                       ("frm", ctypes.c_char * 1024), ("rest", ctypes.c_uint32 * 64)])
    try:
        libc = ctypes.CDLL(None, use_errno=True)
        # Intel Macs keep the 32-bit-inode call under the plain name.
        fn = getattr(libc, "statfs$INODE64", None) if os.uname().machine == "x86_64" else None
        fn = fn or libc.statfs
        fn.argtypes = [ctypes.c_char_p, ctypes.POINTER(_Statfs)]
        buf = _Statfs()
        if fn(os.fsencode(str(folder)), ctypes.byref(buf)) != 0:
            return False
        return not buf.flags & 0x1000            # MNT_LOCAL
    except (OSError, AttributeError, ValueError):
        return False


def _stamp(path):
    """What the library's catalog looks like now: its size and its 100-byte header, which holds
    the counter SQLite moves on every commit. Not its time: a network drive rounds those and may
    answer from a cache. None when there is no such file. For the LIBRARY's file only (see the
    module's last paragraph)."""
    try:
        fd = os.open(str(path), os.O_RDONLY)
    except FileNotFoundError:
        return None
    try:
        _no_cache(fd)
        head = os.pread(fd, 100, 0)
        return "{}:{}".format(os.fstat(fd).st_size, head.hex())
    finally:
        os.close(fd)


def _count_on(path, base):
    """Give a finished snapshot the commit counter that follows `base`'s. SQLite's backup starts
    every copy at 1, so two different catalogs would carry the same header and `_stamp` could not
    tell them apart. Only for a file nobody has open."""
    was = int.from_bytes(bytes.fromhex(base.split(":", 1)[1])[24:28], "big")
    n = ((was + 1) & 0xFFFFFFFF).to_bytes(4, "big")
    with open(path, "r+b", buffering=0) as f:
        for at in (24, 92):                      # the counter, and "this header is for" it
            f.seek(at)
            f.write(n)
        os.fsync(f.fileno())


def _no_cache(fd):
    if fcntl is not None and hasattr(fcntl, "F_NOCACHE"):
        with contextlib.suppress(OSError):
            fcntl.fcntl(fd, fcntl.F_NOCACHE, 1)


def _copy(src, dst):
    """Copy src to dst in large pieces, flushed to disk. Returns the sha256 of what was read."""
    h = hashlib.sha256()
    with open(src, "rb", buffering=0) as r, open(dst, "wb", buffering=0) as w:
        _no_cache(r.fileno())
        while True:
            b = r.read(CHUNK)
            if not b:
                break
            h.update(b)
            view = memoryview(b)
            while view:
                view = view[w.write(view):]
        os.fsync(w.fileno())
    return h.hexdigest()


def _sha(path):
    h = hashlib.sha256()
    with open(path, "rb", buffering=0) as r:
        _no_cache(r.fileno())
        while True:
            b = r.read(CHUNK)
            if not b:
                return h.hexdigest()
            h.update(b)


def _sound(path):
    """Does SQLite find the file whole, with a catalog in it? Only for a file nobody has open."""
    try:
        con = sqlite3.connect(str(path))
        try:
            ok = con.execute("PRAGMA quick_check(1)").fetchone()[0] == "ok"
            return ok and con.execute("SELECT 1 FROM sqlite_master WHERE name='catalog'"
                                      ).fetchone() is not None
        finally:
            con.close()
    except sqlite3.Error:
        return False


# --- one library's working copy --------------------------------------------------------------

class Work:
    """The working copy of one library's catalog, and its road back to the library."""

    def __init__(self, library_db):
        self.library_db = Path(library_db)
        key = hashlib.sha256(str(self.library_db).encode("utf-8")).hexdigest()[:16]
        self.dir = _paths.local_dir() / FOLDER / key
        self.db = self.dir / "catalog.db"
        self._state_file = self.dir / "state.json"
        self._using = None            # a shared lock held while this process uses the copy
        self._keeping = None          # the exclusive lock of the one process that saves
        self._mu = threading.RLock()
        self._stop = threading.Event()
        self._thread = None
        self._changed_at = None       # when the keeper first saw unsaved changes
        self._last_look = None
        self._retry_at = 0.0
        self._failing_since = None
        self._looked_at = None        # when the library was last asked whether it changed
        self._finished = False
        self.problem = None           # None, "conflict", "newer" or "unsaved", for the notice

    # ---- the small state file ----

    def _state(self):
        try:
            d = json.loads(self._state_file.read_text(encoding="utf-8"))
            return d if isinstance(d, dict) else {}
        except (OSError, ValueError):
            return {}

    def _write_state(self, **changes):
        d = self._state()
        d.update(changes)
        d["library"] = str(self.library_db)
        d.setdefault("id", uuid.uuid4().hex[:8])
        tmp = self._state_file.with_name("state.json.tmp")
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(d, f, indent=1)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, self._state_file)
        return d

    @contextlib.contextmanager
    def _locked(self):
        """One process at a time makes, saves or replaces the copy."""
        self.dir.mkdir(mode=0o700, parents=True, exist_ok=True)
        with self._mu, open(self.dir / "work.lock", "a") as f:
            fcntl.flock(f, fcntl.LOCK_EX)
            yield

    def _mark(self):
        """The copy's present state by stat alone. Every commit moves its time."""
        st = os.stat(self.db)
        return [st.st_mtime_ns, st.st_size]

    def unsaved(self):
        return self.db.exists() and self._mark() != self._state().get("saved")

    # ---- making the copy ----

    def open(self):
        """Make the copy, or take up the one that is here. Returns the path to open."""
        with self._locked():
            lib = _stamp(self.library_db)
            st = self._state()
            if self.db.exists() and st.get("base"):
                if lib is not None and lib == st.get("pending"):
                    # The last save reached the library and stopped before it was noted.
                    st = self._write_state(base=lib, saved=st.get("pending_mark"), pending=None)
                if lib is not None and lib != st["base"]:
                    if self._mark() != st.get("saved"):
                        raise Conflict(self)
                    if self._alone():
                        self._fetch()
            else:
                self._fetch()
            self._use()
        return self.db

    def _alone(self):
        """True when no other process has the copy open (so it may be replaced)."""
        with open(self.dir / "use.lock", "a") as f:
            try:
                fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
                return True
            except OSError:
                return False

    def _use(self):
        if self._using is None:
            self._using = open(self.dir / "use.lock", "a")
            fcntl.flock(self._using, fcntl.LOCK_SH)

    def _fetch(self):
        """Copy the library's catalog here. It must hold still for the copy: the same before and
        after, with no unfinished write beside it."""
        new = self.dir / "fetch.db"
        journal = Path(str(self.library_db) + "-journal")
        for attempt in range(COPY_TRIES):
            before = _stamp(self.library_db)
            if before is None:
                raise CatalogWorkError("The library's catalog isn't there: {}".format(self.library_db))
            if not (journal.exists() and journal.stat().st_size):
                started = time.monotonic()
                _copy(self.library_db, new)
                if _stamp(self.library_db) == before and not journal.exists() and _sound(new):
                    # What the library holds now is what the next save has to keep as previous.
                    shutil.copyfile(new, self.dir / "last-saved.db")
                    os.replace(new, self.db)
                    self._write_state(base=before, saved=self._mark(), pending=None)
                    _log.info("catalog: working from a copy on this Mac (%.0f MB in %.0fs)",
                              os.stat(self.db).st_size / 1e6, time.monotonic() - started)
                    return
            if attempt + 1 < COPY_TRIES:
                time.sleep(2)
        with contextlib.suppress(OSError):
            new.unlink()
        raise CatalogWorkError(
            "The library's catalog is being changed by another computer, or a write to it never "
            "finished, so this Mac can't take a copy to work from. Stop Moonglade on every other "
            "computer that uses this library, then start it again here. ({})".format(self.library_db))

    # ---- saving it back ----

    def save(self):
        """Save the working copy to the library if it has changes. True when the library has
        everything. Raises Conflict (nothing written) or OSError (a later try may work)."""
        with self._locked():
            st = self._state()
            snap = self.dir / "saving.db"
            with contextlib.suppress(OSError):
                snap.unlink()
            con = sqlite3.connect(str(self.db), timeout=30)
            try:
                con.execute("BEGIN")
                con.execute("SELECT COUNT(*) FROM sqlite_master").fetchone()
                # A reader's lock is held from here: no commit can land between this and the copy.
                mark = self._mark()
                if mark == st.get("saved"):
                    return True
                out = sqlite3.connect(str(snap))
                try:
                    con.backup(out)
                finally:
                    out.close()
            finally:
                con.close()
            lib = _stamp(self.library_db)
            if lib is None:                      # a drive that went away, not a change
                raise OSError("the library's drive can't be reached")
            if lib != st.get("base"):
                raise Conflict(self)
            _count_on(snap, lib)
            if not _sound(snap):
                raise OSError("the working catalog did not pass SQLite's own check")
            started = time.monotonic()
            beside = self.library_db.with_name("catalog.db.saving-" + st.get("id", "mac"))
            try:
                wrote = _copy(snap, beside)
                if _sha(beside) != wrote:
                    raise OSError("the catalog did not read back as it was written")
                journal = Path(str(self.library_db) + "-journal")
                self._write_state(pending=_stamp(beside), pending_mark=mark)
                if _stamp(self.library_db) != lib or journal.exists():
                    raise Conflict(self)
                os.replace(beside, self.library_db)
            except BaseException:
                with contextlib.suppress(OSError):
                    beside.unlink()
                raise
            kept, last = self.dir / "previous.db", self.dir / "last-saved.db"
            with contextlib.suppress(OSError):
                if last.exists():
                    os.replace(last, kept)
                os.replace(snap, last)
            self._write_state(base=_stamp(self.library_db), saved=mark, pending=None,
                              saved_at=time.time())
            _log.info("catalog: saved to the library (%.0fs)", time.monotonic() - started)
            return self._mark() == mark

    def resolve(self, use):
        """End a Conflict the way the person chose: `use` is "library" or "mac". The other
        catalog is kept beside the working copy. Returns the kept file."""
        with self._locked():
            kept = self.dir / time.strftime("kept-{}-%Y-%m-%d-%H%M%S.db".format(
                "mac" if use == "library" else "library"))
            if use == "library":
                if not self._alone():
                    raise CatalogWorkError("Another Moonglade on this Mac is using this library. "
                                           "Stop it, then start Moonglade again.")
                os.replace(self.db, kept)
                self._fetch()
            else:
                stamp = _stamp(self.library_db)
                _copy(self.library_db, kept)
                if _stamp(self.library_db) != stamp:
                    raise CatalogWorkError("The library's catalog is still being changed by another "
                                           "computer. Stop Moonglade there, then start it again here.")
                self._write_state(base=stamp, pending=None)
            return kept

    # ---- the keeper ----

    def keep(self):
        """Start the background saver (once per process)."""
        with self._mu:
            if self._thread is None:
                self._thread = threading.Thread(target=self._run, daemon=True,
                                                name="moonglade-catalog-keeper")
                self._thread.start()
                atexit.register(self.finish)

    def _own(self):
        """Is this the one process that saves? The first to ask, until it ends."""
        if self._keeping is None:
            f = open(self.dir / "keep.lock", "a")
            try:
                fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except OSError:
                f.close()
                return False
            self._keeping = f
        return True

    def _run(self):
        while not self._stop.wait(TICK_S):
            try:
                if self._own():
                    self.tick(time.monotonic())
            except Exception:                              # noqa: BLE001 -- the saver must live on
                _log.exception("catalog: the saver hit a problem and will try again")

    def tick(self, now):
        """One look: save when changes have stopped, or have gone on long enough."""
        mark = self._mark()
        if mark == self._state().get("saved"):
            self._changed_at = self._last_look = self._failing_since = None
            if self._looked_at is None or now - self._looked_at >= RETRY_S:
                # Nothing to save, but the other computer may have changed the library since.
                # Only said: the copy can't be swapped under the connections using it.
                self._looked_at = now
                with contextlib.suppress(OSError):
                    lib = _stamp(self.library_db)
                    self.problem = ("newer" if lib is not None and lib != self._state().get("base")
                                    else None)
            return
        if self._changed_at is None:
            self._changed_at = now
        if self._last_look is None or self._last_look[0] != mark:
            self._last_look = (mark, now)
        quiet = now - self._last_look[1] >= SAVE_QUIET_S
        if now < self._retry_at or not (quiet or now - self._changed_at >= SAVE_AT_LATEST_S):
            return
        try:
            self.save()
            self._changed_at = self._last_look = self._failing_since = None
            self.problem = None
        except Conflict as e:
            if self.problem != "conflict":
                _log.warning("catalog: %s", e)
            self.problem = "conflict"
            self._retry_at = now + RETRY_S
        except (OSError, sqlite3.Error) as e:
            if self._failing_since is None:
                self._failing_since = now
                _log.warning("catalog: not saved to the library yet (%s); the changes are safe on "
                             "this Mac and it will try again", e)
            if now - self._failing_since >= SAY_AFTER_S:
                self.problem = self.problem or "unsaved"
            self._retry_at = now + RETRY_S

    def finish(self):
        """The process is ending: save what is unsaved, unless another process is the saver. A
        drive that stopped answering can hold a read for minutes, so the wait has an end."""
        self._stop.set()
        if self._finished:
            return
        self._finished = True

        def last():
            try:
                if self.db.exists() and self._own() and self.unsaved():
                    self.save()
            except Exception as e:                         # noqa: BLE001 -- never block the exit
                _log.warning("catalog: not saved to the library (%s); the changes are safe on "
                             "this Mac and are saved at the next start", e)
        t = threading.Thread(target=last, daemon=True, name="moonglade-catalog-last-save")
        try:
            t.start()
        except RuntimeError:                               # too late in the exit for a thread
            return last()
        t.join(FINISH_WAIT_S)
        if t.is_alive():
            _log.warning("catalog: the library's drive isn't answering; the changes are safe on "
                         "this Mac and are saved at the next start")


# --- what the rest of the app asks -------------------------------------------------------------

_WORKS = {}                   # the db_path as asked -> its Work, or None for "open it directly"
_WORKS_LOCK = threading.Lock()


def path_for(db_path):
    """The file to open for the catalog `db_path`: itself, or this Mac's working copy of it.
    Raises CatalogWorkError (Conflict included) when a network library has no usable copy."""
    key = str(db_path)
    if key in _WORKS:
        work = _WORKS[key]
        return Path(db_path) if work is None else work.db
    if fcntl is None:
        _WORKS[key] = None
        return Path(db_path)
    with _WORKS_LOCK:
        if key not in _WORKS:
            db = Path(os.path.abspath(key))
            if not db.exists():
                return Path(db_path)                       # no catalog yet: ask again next time
            work = None
            if is_network(db.parent):
                same = [w for w in _WORKS.values() if w is not None and w.library_db == db]
                work = same[0] if same else Work(db)
                work.open()
                work.keep()
            _WORKS[key] = work
        work = _WORKS[key]
    return Path(db_path) if work is None else work.db


def finish():
    """Save every working copy now (the server calls it as it stops)."""
    for work in {id(w): w for w in _WORKS.values() if w is not None}.values():
        work.finish()


def notice():
    """What a person should know about a catalog that isn't reaching its library, as
    (title, message), or None."""
    for work in list(_WORKS.values()):
        if work is None or work.problem is None:
            continue
        if work.problem == "conflict":
            return ("Another computer changed this library",
                    "Your changes are kept on this Mac and nothing was overwritten. Stop Moonglade on "
                    "the other computer, then restart it here to choose which catalog to use.")
        if work.problem == "newer":
            return ("Another computer changed this library",
                    "This Mac is still showing the catalog as it was. Restart Moonglade here to "
                    "pick up the changes.")
        return ("Changes not saved to the library yet",
                "The library's drive can't be reached. Your changes are safe on this Mac and are "
                "saved as soon as the drive is back.")
    return None
