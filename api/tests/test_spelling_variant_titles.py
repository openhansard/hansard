import pytest
from fastapi.testclient import TestClient

pytestmark = pytest.mark.database


def test_a_title_search_names_the_spelling_it_added(api_client: TestClient) -> None:
    labour_response = api_client.get("/search/reports", params={"q": "labour"}).json()
    labor_response = api_client.get("/search/reports", params={"q": "labor"}).json()

    assert labour_response["added_forms"] == [
        {
            "typed_word": "labour",
            "added_form": "labor",
            "is_added_form_more_common": False,
        }
    ]
    assert labour_response["total_count"] == labor_response["total_count"]
    assert labour_response["total_count"] > 0
