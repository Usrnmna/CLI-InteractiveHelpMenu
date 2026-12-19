"""Per-user command and option identities. Never persist menu text or shell input."""

from contextlib import contextmanager
import fcntl
import json
import os
from pathlib import Path
import secrets
import stat


LIMIT = 1024 * 1024
NAME = "favourites.json"


@contextmanager
def _directory(write):
    """Pin the private user directory and serialize edits without a lock file."""
    base = Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local/share")
    if not base.is_absolute():
        raise ValueError("Use an absolute data directory.")
    folder = base / "cli-interactive-help-user"
    if write:
        folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    fd = os.open(folder, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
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


def _read(fd):
    """Read bounded, validated identities in save order. Never silently reset corrupt data."""
    try:
        source = os.open(NAME, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=fd)
    except FileNotFoundError:
        return {}
    with os.fdopen(source, "rb") as stream:
        info = os.fstat(source)
        _private(info)
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
            raise ValueError("Expected a regular favourites file.")
        raw = stream.read(LIMIT + 1)
    if len(raw) > LIMIT:
        raise ValueError("Favourites file too large.")
    entries = json.loads(raw.decode("utf-8"))
    if not isinstance(entries, list):
        raise ValueError("Expected a favourites list.")
    saved = {}
    for item in entries:
        if not isinstance(item, dict) or set(item) != {"command", "flag"}:
            raise ValueError("Invalid favourite.")
        command, flag = item["command"], item["flag"]
        if not isinstance(command, list) or not command or not all(
                isinstance(word, str) and word and word.isascii() and word.isprintable() and " " not in word
                for word in [*command, flag]):
            raise ValueError("Invalid favourite identity.")
        key = (tuple(command), flag)
        if key in saved:
            raise ValueError("Duplicate favourite.")
        saved[key] = item
    return saved


def flags(command):
    """Return this command's saved spellings. Opening a view creates no state."""
    try:
        with _directory(False) as fd:
            saved = _read(fd)
    except FileNotFoundError:
        return []
    return [flag for path, flag in saved if path == tuple(command)]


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
        data = (json.dumps(list(saved.values()), indent=2) + "\n").encode("utf-8")
        if len(data) > LIMIT:
            raise ValueError("Too many favourites.")
        temporary = ".favourites-" + secrets.token_hex(12)
        target = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600, dir_fd=fd)
        try:
            with os.fdopen(target, "wb") as stream:
                stream.write(data)
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temporary, NAME, src_dir_fd=fd, dst_dir_fd=fd)
        except BaseException:
            os.unlink(temporary, dir_fd=fd)
            raise
        return [name for path, name in saved if path == key[0]]
