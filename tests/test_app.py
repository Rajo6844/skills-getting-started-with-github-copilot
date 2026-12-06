from copy import deepcopy

import pytest
from fastapi import HTTPException

import src.app as app_module


@pytest.fixture(autouse=True)
def restore_activities():
    original_activities = deepcopy(app_module.activities)
    yield
    app_module.activities.clear()
    app_module.activities.update(original_activities)


def test_root_redirects_to_activity_page():
    response = app_module.root()

    assert response.status_code == 307
    assert response.headers["location"] == "/static/index.html"


def test_get_activities_returns_activity_data():
    result = app_module.get_activities()

    assert "Chess Club" in result
    assert {
        "description",
        "schedule",
        "max_participants",
        "participants",
    } <= result["Chess Club"].keys()


def test_signup_adds_participant():
    activity_name = "Chess Club"
    email = "new.student@mergington.edu"

    result = app_module.signup_for_activity(activity_name, email)

    assert result == {"message": f"Signed up {email} for {activity_name}"}
    assert email in app_module.activities[activity_name]["participants"]


def test_signup_for_unknown_activity_raises_not_found():
    with pytest.raises(HTTPException) as exc_info:
        app_module.signup_for_activity("Unknown Activity", "student@mergington.edu")

    assert exc_info.value.status_code == 404
    assert exc_info.value.detail == "Activity not found"


def test_unregister_removes_participant():
    activity_name = "Chess Club"
    email = "michael@mergington.edu"

    result = app_module.unregister_from_activity(activity_name, email)

    assert result == {"message": f"Unregistered {email} from {activity_name}"}
    assert email not in app_module.activities[activity_name]["participants"]


def test_unregister_from_unknown_activity_raises_not_found():
    with pytest.raises(HTTPException) as exc_info:
        app_module.unregister_from_activity(
            "Unknown Activity", "student@mergington.edu"
        )

    assert exc_info.value.status_code == 404
    assert exc_info.value.detail == "Activity not found"


def test_unregister_unknown_participant_raises_not_found():
    with pytest.raises(HTTPException) as exc_info:
        app_module.unregister_from_activity(
            "Chess Club", "unknown.student@mergington.edu"
        )

    assert exc_info.value.status_code == 404
    assert exc_info.value.detail == "Participant not found"
