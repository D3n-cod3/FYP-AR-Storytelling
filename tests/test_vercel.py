"""Settings used when the site runs on Vercel (which sets the VERCEL environment variable)."""
import importlib

import pytest
from sqlalchemy.pool import NullPool

import susuyan.config as config_module


def load_config(monkeypatch, **env):
    for key in ("VERCEL", "SUSUYAN_SECRET_KEY", "SUSUYAN_DATABASE_URL", "SUSUYAN_DB_PASSWORD"):
        monkeypatch.delenv(key, raising=False)
    for key, value in env.items():
        monkeypatch.setenv(key, value)
    return importlib.reload(config_module).Config


@pytest.fixture(autouse=True)
def restore_config(monkeypatch):
    yield
    monkeypatch.undo()  # put the environment back first, then rebuild the normal settings
    importlib.reload(config_module)


def test_local_settings_are_unchanged(monkeypatch):
    Config = load_config(monkeypatch)
    assert Config.SQLALCHEMY_ENGINE_OPTIONS == {"pool_pre_ping": True}


def test_vercel_skips_prepared_statements(monkeypatch):
    Config = load_config(monkeypatch, VERCEL="1", SUSUYAN_SECRET_KEY="a-real-secret")
    # Supabase's transaction pooler can't keep prepared statements or long-lived connections
    assert Config.SQLALCHEMY_ENGINE_OPTIONS["poolclass"] is NullPool
    assert Config.SQLALCHEMY_ENGINE_OPTIONS["connect_args"] == {"prepare_threshold": None}


def test_vercel_refuses_the_development_secret_key(monkeypatch):
    with pytest.raises(RuntimeError, match="SUSUYAN_SECRET_KEY"):
        load_config(monkeypatch, VERCEL="1", SUSUYAN_SECRET_KEY=config_module.DEV_SECRET_KEY)


def test_csrf_token_lasts_for_the_whole_session(monkeypatch):
    # A page left open before a demo must still be able to send answers (default expiry is 1 hour).
    Config = load_config(monkeypatch)
    assert Config.WTF_CSRF_TIME_LIMIT is None
