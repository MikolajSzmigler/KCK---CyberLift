from pathlib import Path

import pytest

from cybertrener.config import AppConfig, ConfigError, load_config, resolve_config_path


def test_defaults_without_file():
    assert load_config(None) == AppConfig()


def test_overrides_and_nested_tables(tmp_path):
    path = tmp_path / "cfg.toml"
    path.write_text(
        """
[cameras]
max_skew_s = 0.1
[cameras.front]
source = "http://192.168.0.10:8080/video"
rotate = 90
[voice]
listen = false
[exercise]
max_torso_lean_deg = 45.0
""",
        encoding="utf-8",
    )
    config = load_config(path)
    assert config.cameras.front.source == "http://192.168.0.10:8080/video"
    assert config.cameras.front.rotate == 90
    assert config.cameras.side == AppConfig().cameras.side
    assert config.cameras.max_skew_s == 0.1
    assert config.voice.listen is False
    assert config.exercise == {"max_torso_lean_deg": 45.0}


def test_unknown_key_is_an_error(tmp_path):
    path = tmp_path / "cfg.toml"
    path.write_text("[voice]\nlissten = true\n", encoding="utf-8")
    with pytest.raises(ConfigError, match="lissten"):
        load_config(path)


def test_missing_file_is_an_error(tmp_path):
    with pytest.raises(ConfigError):
        load_config(tmp_path / "nope.toml")


def test_explicit_config_path_wins(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "config").mkdir()
    (tmp_path / "config" / "local.toml").write_text("", encoding="utf-8")

    assert resolve_config_path("other.toml") == Path("other.toml")


def test_local_config_is_used_when_present(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "config").mkdir()
    (tmp_path / "config" / "local.toml").write_text(
        "[cameras.side]\nrotate = 90\n", encoding="utf-8"
    )

    path = resolve_config_path(None)

    assert path == Path("config/local.toml")
    assert load_config(path).cameras.side.rotate == 90


def test_defaults_when_no_local_config(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    assert resolve_config_path(None) is None
