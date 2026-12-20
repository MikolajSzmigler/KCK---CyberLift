"""Application configuration: typed defaults, optionally overridden by a TOML file."""

from __future__ import annotations

import dataclasses
import tomllib
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any, TypeVar

T = TypeVar("T")


class ConfigError(ValueError):
    """Raised when a configuration file contains unknown or malformed entries."""


@dataclass(frozen=True)
class CameraConfig:
    #: Device index (0, 1, ...), stream URL (e.g. phone IP camera) or a video file path.
    source: int | str = 0
    #: Clockwise rotation in degrees (0/90/180/270); phones often stream sideways.
    rotate: int = 0
    #: Flip horizontally *before* analysis. Leave off unless the source is already mirrored.
    mirror: bool = False


@dataclass(frozen=True)
class CamerasConfig:
    front: CameraConfig = CameraConfig(source=0)
    side: CameraConfig = CameraConfig(source=1)
    #: A view with no new frame for this long is treated as lost.
    stale_after_s: float = 0.7
    reconnect_s: float = 2.0


@dataclass(frozen=True)
class PoseConfig:
    model_complexity: int = 1
    min_detection_confidence: float = 0.5
    min_tracking_confidence: float = 0.5


@dataclass(frozen=True)
class AppConfig:
    cameras: CamerasConfig = CamerasConfig()
    pose: PoseConfig = PoseConfig()


def build_dataclass(cls: type[T], data: Mapping[str, Any], *, path: str = "") -> T:
    """Instantiate dataclass ``cls`` from a mapping, recursing into nested dataclasses.

    Unknown keys raise :class:`ConfigError` so that typos never pass silently.
    """
    known = {f.name: f for f in dataclasses.fields(cls)}  # type: ignore[arg-type]
    unknown = sorted(set(data) - set(known))
    if unknown:
        where = path.rstrip(".") or cls.__name__
        raise ConfigError(f"nieznane klucze w sekcji [{where}]: {', '.join(unknown)}")

    kwargs: dict[str, Any] = {}
    for name, value in data.items():
        default = known[name].default
        if dataclasses.is_dataclass(default):
            if not isinstance(value, Mapping):
                raise ConfigError(f"[{path}{name}] musi być tabelą")
            # Missing keys keep the defaults of this instance.
            merged = {**dataclasses.asdict(default), **value}
            kwargs[name] = build_dataclass(type(default), merged, path=f"{path}{name}.")
        else:
            kwargs[name] = value
    return cls(**kwargs)


#: Picked up automatically (relative to the working directory) when no explicit file is given.
DEFAULT_LOCAL_CONFIG = Path("config/local.toml")


def resolve_config_path(explicit: Path | str | None = None) -> Path | None:
    """The file to load: the explicit one, else ``config/local.toml`` if present, else ``None``."""
    if explicit is not None:
        return Path(explicit)
    return DEFAULT_LOCAL_CONFIG if DEFAULT_LOCAL_CONFIG.is_file() else None


def load_config(path: Path | str | None = None) -> AppConfig:
    """Load configuration; with ``path=None`` the built-in defaults are returned."""
    if path is None:
        return AppConfig()
    path = Path(path)
    try:
        with path.open("rb") as fh:
            data = tomllib.load(fh)
    except FileNotFoundError as exc:
        raise ConfigError(f"nie znaleziono pliku konfiguracji: {path}") from exc
    except tomllib.TOMLDecodeError as exc:
        raise ConfigError(f"błąd składni w {path}: {exc}") from exc
    return build_dataclass(AppConfig, data)
