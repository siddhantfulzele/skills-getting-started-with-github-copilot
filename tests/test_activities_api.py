import pytest
from fastapi.testclient import TestClient

from src.app import activities, app


ACTIVITY_NAME = "Test Activity"
PARTICIPANT_EMAIL = "student@example.edu"


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setitem(
        activities,
        ACTIVITY_NAME,
        {
            "description": "Activity used for API tests",
            "schedule": "Fridays",
            "max_participants": 10,
            "participants": [],
        },
    )
    with TestClient(app) as test_client:
        yield test_client


def test_get_activities_includes_activity_and_participants(client):
    response = client.get("/activities")

    assert response.status_code == 200
    assert response.json()[ACTIVITY_NAME]["participants"] == []


def test_signup_adds_participant(client):
    response = client.post(
        f"/activities/{ACTIVITY_NAME}/signup",
        params={"email": PARTICIPANT_EMAIL},
    )

    assert response.status_code == 200
    assert response.json() == {
        "message": f"Signed up {PARTICIPANT_EMAIL} for {ACTIVITY_NAME}"
    }
    participants = client.get("/activities").json()[ACTIVITY_NAME]["participants"]
    assert PARTICIPANT_EMAIL in participants


def test_signup_rejects_duplicate_participant(client):
    signup_url = f"/activities/{ACTIVITY_NAME}/signup"
    client.post(signup_url, params={"email": PARTICIPANT_EMAIL})

    response = client.post(signup_url, params={"email": PARTICIPANT_EMAIL})

    assert response.status_code == 400
    assert response.json()["detail"] == "Student is already signed up"
    assert client.get("/activities").json()[ACTIVITY_NAME]["participants"] == [
        PARTICIPANT_EMAIL
    ]


def test_signup_returns_not_found_for_unknown_activity(client):
    response = client.post(
        "/activities/Unknown Activity/signup",
        params={"email": PARTICIPANT_EMAIL},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"


def test_unregister_removes_participant(client):
    signup_url = f"/activities/{ACTIVITY_NAME}/signup"
    client.post(signup_url, params={"email": PARTICIPANT_EMAIL})

    response = client.delete(signup_url, params={"email": PARTICIPANT_EMAIL})

    assert response.status_code == 200
    assert response.json() == {
        "message": f"Unregistered {PARTICIPANT_EMAIL} from {ACTIVITY_NAME}"
    }
    participants = client.get("/activities").json()[ACTIVITY_NAME]["participants"]
    assert PARTICIPANT_EMAIL not in participants


def test_unregister_returns_not_found_for_unknown_activity(client):
    response = client.delete(
        "/activities/Unknown Activity/signup",
        params={"email": PARTICIPANT_EMAIL},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"


def test_unregister_returns_not_found_for_unregistered_participant(client):
    response = client.delete(
        f"/activities/{ACTIVITY_NAME}/signup",
        params={"email": PARTICIPANT_EMAIL},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Student is not signed up for this activity"
