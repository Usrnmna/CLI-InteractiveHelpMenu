"""Validate discovery policy without importing the help parsers and probe machinery."""

from dataclasses import dataclass
import os
from pathlib import Path

from errors import HelpError


@dataclass(frozen=True)
class Settings:
    """Expose discovery policy and cache timing without executable configuration."""

    mode: str = "auto"
    timeout: float = 2.0
    cache_ttl: int = 86400
    cache_dir: Path | None = None

    @classmethod
    def from_environment(cls):
        """Validate exported policy values and select the per-user cache directory."""
        mode = os.environ.get("CLI_HELP_DISCOVERY", "auto")
        if mode not in ("auto", "man", "off"):
            raise HelpError("CLI_HELP_DISCOVERY must be auto, man, or off.")
        try:
            timeout = float(os.environ.get("CLI_HELP_DISCOVERY_TIMEOUT", "2"))
            ttl = int(os.environ.get("CLI_HELP_CACHE_TTL", "86400"))
        except ValueError as error:
            raise HelpError("Discovery timeout and cache TTL must be numbers.") from error
        if not 0.05 <= timeout <= 30 or not 0 <= ttl <= 604800:
            raise HelpError("Discovery timeout must be 0.05-30 seconds; cache TTL must be 0-604800 seconds.")
        default = Path(os.environ.get("XDG_CACHE_HOME", str(Path.home() / ".cache"))) / "cli-interactive-help"
        cache_dir = Path(os.environ.get("CLI_HELP_CACHE_DIR", str(default))).expanduser()
        return cls(mode, timeout, ttl, cache_dir)
