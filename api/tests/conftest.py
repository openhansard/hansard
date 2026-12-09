import os

_SCRATCH_DATABASE_URL = (
    "postgresql+psycopg://user:password@localhost:5435/hansard_launch"
)
_SCRATCH_HOST = "localhost"
_SCRATCH_PORT = 5435
_SCRATCH_DATABASE = "hansard_launch"
_DESKTOP_COPY_URL_VARIABLE = "TEST_DESKTOP_COPY_DATABASE_URL"
_DESKTOP_COPY_HOST = "localhost"
_DESKTOP_COPY_PORT = 5437
_DESKTOP_COPY_DATABASE = "hansard_positions"
_SPEECH_ROWS_MARKER = "speech_rows"
_DATABASE_MARKER = "database"
_WRONG_DATABASE_EXIT_CODE = 1

os.environ["DATABASE_URL"] = os.environ.get(
    _DESKTOP_COPY_URL_VARIABLE, _SCRATCH_DATABASE_URL
)

from collections import OrderedDict

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.engine import URL, make_url

from main import app
from middleware import response_cache, search_rate_limit
from settings import settings


def _is_scratch_database_url(database_url: URL) -> bool:
    return (
        database_url.host == _SCRATCH_HOST
        and database_url.port == _SCRATCH_PORT
        and database_url.database == _SCRATCH_DATABASE
    )


def _is_desktop_copy_database_url(database_url: URL) -> bool:
    return (
        database_url.host == _DESKTOP_COPY_HOST
        and database_url.port == _DESKTOP_COPY_PORT
        and database_url.database == _DESKTOP_COPY_DATABASE
    )


def pytest_sessionstart(session: pytest.Session) -> None:
    database_url = make_url(settings.database_url)
    if _is_scratch_database_url(database_url):
        return
    if _DESKTOP_COPY_URL_VARIABLE in os.environ and _is_desktop_copy_database_url(
        database_url
    ):
        return
    pytest.exit(
        "DATABASE_URL points at neither the scratch database nor the desktop copy.",
        returncode=_WRONG_DATABASE_EXIT_CODE,
    )


def _skip_item_for_database(item: pytest.Item, is_desktop_copy: bool) -> None:
    is_database = item.get_closest_marker(_DATABASE_MARKER) is not None
    is_speech_rows = item.get_closest_marker(_SPEECH_ROWS_MARKER) is not None
    if is_desktop_copy and is_database and not is_speech_rows:
        item.add_marker(
            pytest.mark.skip(
                reason="This test seeds or expects the scratch database, not the desktop copy."
            )
        )
    if not is_desktop_copy and is_speech_rows:
        item.add_marker(
            pytest.mark.skip(
                reason="The scratch database has no speech rows, so this test needs the desktop copy."
            )
        )


def pytest_collection_modifyitems(
    config: pytest.Config, items: list[pytest.Item]
) -> None:
    is_desktop_copy = _DESKTOP_COPY_URL_VARIABLE in os.environ
    for item in items:
        _skip_item_for_database(item, is_desktop_copy)


@pytest.fixture(autouse=True)
def reset_response_cache(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(response_cache, "_cache_key_to_cached_response", {})


@pytest.fixture(autouse=True)
def reset_search_rate_limit(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(
        search_rate_limit, "_client_address_to_search_times", OrderedDict()
    )


@pytest.fixture
def api_client() -> TestClient:
    return TestClient(app)


@pytest.fixture(scope="session")
def website_client(tmp_path_factory: pytest.TempPathFactory) -> TestClient:
    frontend_dist_path = tmp_path_factory.mktemp("frontend_dist")
    (frontend_dist_path / "index.html").write_text("<html><head></head></html>")
    os.environ["FRONTEND_DIST_PATH"] = str(frontend_dist_path)
    os.environ["PUBLIC_MODE"] = "true"
    import website

    return TestClient(website.app)
