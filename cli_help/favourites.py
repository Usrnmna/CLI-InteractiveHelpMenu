"""Explicit favourites and separate opt-in recent identities. Never persist menu text or shell input."""

from contextlib import contextmanager
import fcntl
import json
import os
from pathlib import Path
import secrets
import stat


LIMIT = 1024 * 1024
NAME = "favourites.json"
RECENT = "recent-options.json"
PER_COMMAND = 20
TOTAL = 1000


@contextmanager
def _directory(write, *, recent=False, create=True):
    """Pin the private user directory and serialize edits without a lock file."""
    variable, fallback = ("XDG_STATE_HOME", ".local/state") if recent else ("XDG_DATA_HOME", ".local/share")
    base = Path(os.environ.get(variable) or Path.home() / fallback)
    if not base.is_absolute():
        raise ValueError("Use an absolute data directory.")
    folder = base / "cli-interactive-help-user"
    if write and create:
        folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    try:
        fd = os.open(folder, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    except FileNotFoundError:
        if create:
            raise
        yield None
        return
    try:
        _private(os.fstat(fd))
        if write:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield fd
    finally:
        os.close(fd)


def _private(info):
    """Reject shared or foreign state instead of changing another user's permissions."""
    if info.st_uid != os.geteuid() or info.st_mode & 0o077:
        raise ValueError("Expected private user data.")


def _read(fd, name=NAME):
    """Read bounded, validated identities in save order. Never silently reset corrupt data."""
    try:
        source = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=fd)
    except FileNotFoundError:
        return {}
    with os.fdopen(source, "rb") as stream:
        info = os.fstat(source)
        _private(info)
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
            raise ValueError("Expected a regular private file.")
        raw = stream.read(LIMIT + 1)
    if len(raw) > LIMIT:
        raise ValueError("Private file too large.")
    entries = json.loads(raw.decode("utf-8"))
    if not isinstance(entries, list):
        raise ValueError("Expected an identity list.")
    saved = {}
    counts = {}
    for item in entries:
        if not isinstance(item, dict) or set(item) != {"command", "flag"}:
            raise ValueError("Invalid entry.")
        command, flag = item["command"], item["flag"]
        if not isinstance(command, list) or not command or not all(
                isinstance(word, str) and word and word.isascii() and word.isprintable() and " " not in word
                for word in [*command, flag]):
            raise ValueError("Invalid option identity.")
        key = (tuple(command), flag)
        if key in saved:
            raise ValueError("Duplicate entry.")
        if name == RECENT:
            counts[key[0]] = counts.get(key[0], 0) + 1
            if len(entries) > TOTAL or counts[key[0]] > PER_COMMAND:
                raise ValueError("Recent list exceeds retention limits.")
        saved[key] = item
    return saved


def identities(command=None, flag=None, *, recent=False):
    """Read only the explicitly selected store and filter exact identities in file order."""
    if flag is not None and not command:
        raise ValueError("An option needs an exact command.")
    with _directory(False, recent=recent, create=False) as fd:
        if fd is None:
            return []
        saved = _read(fd, RECENT if recent else NAME)
    if command is None:
        return list(saved.values())
    path = tuple(command)
    return [item for (owner, name), item in saved.items()
            if owner == path and (flag is None or name == flag)]


def flags(command, *, recent=False):
    """Return this command's saved spellings. Opening a view creates no state."""
    return [item["flag"] for item in identities(command, recent=recent)]


def change(command, flag, *, save):
    """Set the requested membership under lock and return the command's saved flags.

    A second session may already have made the displayed change. In that case
    leave the file untouched, including its save order and unrelated entries.
    """
    with _directory(True) as fd:
        saved = _read(fd)
        key = (tuple(command), flag)
        if (key in saved) == save:
            return [name for path, name in saved if path == key[0]]
        if save:
            saved[key] = {"command": list(command), "flag": flag}
        else:
            del saved[key]
        _write(fd, NAME, list(saved.values()))
        return [name for path, name in saved if path == key[0]]


def move(command, flag, destination, expected):
    """Commit a single preview against its exact command snapshot.

    Return the current list and whether the snapshot matched. Keep unrelated
    entries in their original slots, including writes from other sessions.
    """
    path = tuple(command)
    with _directory(True, create=False) as fd:
        saved = _read(fd) if fd is not None else {}
        current = [name for owner, name in saved if owner == path]
        if current != expected or flag not in current:
            return current, False
        if not 0 <= destination < len(current):
            raise ValueError("Invalid destination.")
        source = current.index(flag)
        if source != destination:
            current.insert(destination, current.pop(source))
            order = iter(current)
            rows = [saved[path, next(order)] if owner == path else item
                    for (owner, _), item in saved.items()]
            _write(fd, NAME, rows)
        return current, True


def _write(fd, name, rows):
    """Atomically replace one bounded identity list under its directory lock."""
    data = (json.dumps(rows, indent=2) + "\n").encode("utf-8")
    if len(data) > LIMIT:
        raise ValueError("Too many entries.")
    temporary = "." + name + "-" + secrets.token_hex(12)
    target = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600, dir_fd=fd)
    try:
        with os.fdopen(target, "wb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, name, src_dir_fd=fd, dst_dir_fd=fd)
    except BaseException:
        os.unlink(temporary, dir_fd=fd)
        raise


def record_recent(command, flag):
    """Move a bundled option to the front, evicting oldest entries under both caps."""
    path = tuple(command)
    key = (path, flag)
    with _directory(True, recent=True) as fd:
        previous = _read(fd, RECENT)
        if next(iter(previous), None) == key:
            return
        saved = {key: {"command": list(path), "flag": flag}}
        count = 1
        for identity, entry in previous.items():
            if len(saved) == TOTAL:
                break
            if identity == key:
                continue
            if identity[0] == path:
                if count == PER_COMMAND:
                    continue
                count += 1
            saved[identity] = entry
        _write(fd, RECENT, list(saved.values()))


def clear_recent(command=None, flag=None):
    """Preserve the menu's independent recent removal operation."""
    return clear(command, flag, recent=True)


def clear(command=None, flag=None, *, recent=False):
    """Forget all, one command or one spelling, even when recording is disabled.

    Never create an absent store. Explicit clear-all can remove a damaged
    private file without parsing it. Reject links and foreign or shared files.
    """
    if flag is not None and not command:
        raise ValueError("An option needs an exact command.")
    name = RECENT if recent else NAME
    with _directory(True, recent=recent, create=False) as fd:
        if fd is None:
            return []
        if command is None:
            try:
                info = os.stat(name, dir_fd=fd, follow_symlinks=False)
            except FileNotFoundError:
                return []
            _private(info)
            if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
                raise ValueError("Expected a regular private file.")
            os.unlink(name, dir_fd=fd)
            return []
        path = tuple(command)
        saved = _read(fd, name)
        retained = {key: item for key, item in saved.items()
                    if key[0] != path or (flag is not None and key[1] != flag)}
        if len(retained) != len(saved):
            if retained:
                _write(fd, name, list(retained.values()))
            else:
                os.unlink(name, dir_fd=fd)
        return [spelling for owner, spelling in retained if owner == path]
