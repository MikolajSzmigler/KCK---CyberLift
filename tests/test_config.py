from pathlib import Path

import pytest

from cybertrener.config import AppConfig, ConfigError, load_config, resolve_config_path


def test_defaults_without_file():
    assert load_config(None) == AppConfig()


def test_overrides_and_nested_tables(tmp_path):
    path = tmp_path / "cfg.toml"
    path.write_text('[cameras.front]\nsource = "film.mp4"\nrotate = 90\n', encoding="utf-8")
    config = load_config(path)
    assert config.cameras.front.source == "film.mp4"
    assert config.cameras.front.rotate == 90
    assert config.cameras.side == AppConfig().cameras.side


def test_unknown_key_is_an_error(tmp_path):
    path = tmp_path / "cfg.toml"
    path.write_text("[cameras]\nstale_afer_s = 1\n", encoding="utf-8")
    with pytest.raises(ConfigError, match="stale_afer_s"):
        load_config(path)


def test_missing_file_is_an_error(tmp_path):
    with pytest.raises(ConfigError):
        load_config(tmp_path / "nope.toml")


def test_the_example_config_loads():
    example = Path(__file__).parents[1] / "config" / "example.toml"
    assert load_config(example) == AppConfig()


def test_local_config_is_used_when_present(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    assert resolve_config_path(None) is None
    (tmp_path / "config").mkdir()
    (tmp_path / "config" / "local.toml").write_text("", encoding="utf-8")
    assert resolve_config_path(None) == Path("config/local.toml")
    assert resolve_config_path("other.toml") == Path("other.toml")
