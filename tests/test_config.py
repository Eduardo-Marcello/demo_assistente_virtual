from app.config import get_settings


def test_settings_read_threshold_from_env(monkeypatch) -> None:
    monkeypatch.setenv("HANDOFF_SIMILARITY_THRESHOLD", "0.5")
    get_settings.cache_clear()
    try:
        assert get_settings().handoff_similarity_threshold == 0.5
    finally:
        get_settings.cache_clear()
