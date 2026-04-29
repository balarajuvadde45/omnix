"""Configuration parsing regression tests."""

from app.config import Settings


def test_debug_accepts_release_string():
    """DEBUG should safely parse common deployment labels."""
    settings = Settings(DEBUG="release")
    assert settings.DEBUG is False


def test_allowed_origins_accepts_csv():
    """ALLOWED_ORIGINS should support CSV style env values."""
    settings = Settings(ALLOWED_ORIGINS="http://a.local,http://b.local")
    assert settings.ALLOWED_ORIGINS == ["http://a.local", "http://b.local"]
