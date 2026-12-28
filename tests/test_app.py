from pathlib import Path

import pytest
import requests
import streamlit as st
from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).parent.parent / "app.py")


@pytest.fixture(autouse=True)
def clear_cache():
    st.cache_data.clear()


def recommend(monkeypatch, get, key="test"):
    monkeypatch.setenv("TMDB_API_KEY", key)
    monkeypatch.setattr(requests, "get", get)
    app = AppTest.from_file(APP, default_timeout=30).run()
    return app.button[0].click().run()


def test_recommends_without_a_key(monkeypatch):
    def no_request(*args, **kwargs):
        raise AssertionError("Must not call TMDB without a key")

    app = recommend(monkeypatch, no_request, key="")
    assert not app.exception
    assert "TMDB_API_KEY" in app.info[0].value
    assert len([m for m in app.markdown if m.value.startswith("**")]) == 5


def test_still_recommends_when_tmdb_is_down(monkeypatch):
    def fail(*args, **kwargs):
        raise requests.ConnectionError

    app = recommend(monkeypatch, fail)
    assert not app.exception
    assert len([m for m in app.markdown if m.value.startswith("**")]) == 5


def test_shows_posters(monkeypatch):
    class Reply:
        def raise_for_status(self):
            pass

        def json(self):
            return {"poster_path": "/poster.jpg"}

    app = recommend(monkeypatch, lambda *args, **kwargs: Reply())
    assert not app.exception
    assert len(app.get("image")) == 5
