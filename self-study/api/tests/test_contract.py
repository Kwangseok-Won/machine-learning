import json

import schemathesis
from hypothesis import Phase, given, settings

from export_openapi import CONTRACT

STUDY = "/api/study"
PAGE = STUDY + "/{key}"


def test_export_matches_served_schema(client):
    schema = client.get("/api/openapi.json").json()
    assert schema == json.loads(CONTRACT.read_text(encoding="utf-8"))
    patch = schema["components"]["schemas"]["StudyPatch"]
    assert patch["minProperties"] == 1
    assert not patch["additionalProperties"]
    assert all("default" not in spec for spec in patch["properties"].values())
    for path in schema["paths"].values():
        for operation in path.values():
            for status, response in operation["responses"].items():
                if int(status) >= 400:
                    assert set(response["content"]) == {"application/problem+json"}


def test_generated_round_trips(client):
    # Only TestClient sends requests. All operations share the isolated SQLite
    # fixture and the same anonymous cookie, with each example clearing its key.
    contract = schemathesis.openapi.from_path(CONTRACT)
    update = contract[PAGE]["patch"]
    contract["/api/health"]["get"].validate_response(client.get("/api/health"))
    contract[STUDY]["get"].validate_response(client.get(STUDY))
    error = client.patch(STUDY + "/ch1", json={})
    assert error.status_code == 422
    update.validate_response(error)

    @settings(max_examples=12, derandomize=True, deadline=None, phases=[Phase.generate])
    @given(case=update.as_strategy())
    def round_trip(case):
        path = case.formatted_path
        changed = client.patch(path, json=case.body)
        assert changed.status_code == 200, changed.text
        update.validate_response(changed, case=case)
        history = client.get(STUDY)
        contract[STUDY]["get"].validate_response(history)
        assert history.json()["entries"] == [changed.json()]
        removed = client.delete(path)
        assert removed.status_code == 204
        contract[PAGE]["delete"].validate_response(removed)

    round_trip()
