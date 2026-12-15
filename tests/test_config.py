def test_bad_numeric_env_names_the_variable(monkeypatch):
    import pytest

    from glide.config import ConfigError, load_config

    for value in ("four", ""):
        monkeypatch.setenv("GLIDE_FPS", value)
        with pytest.raises(ConfigError, match="GLIDE_FPS must be a number"):
            load_config()
