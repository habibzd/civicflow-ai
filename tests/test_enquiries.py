from sqlalchemy import func, select

from app.models import Enquiry

UNKNOWN_ID = "3fa85f64-5717-4562-b3fc-2c963f66afa6"


def count_rows(session):
    return session.scalar(select(func.count()).select_from(Enquiry))


def test_create_enquiry_saves_with_safe_defaults(client, db_session):
    response = client.post("/enquiries", json={"text": "Our recycling bin was missed."})
    assert response.status_code == 201
    body = response.json()
    assert body["text"] == "Our recycling bin was missed."
    assert body["status"] == "needs_human_review"
    assert body["category"] is None
    assert body["priority"] is None
    assert count_rows(db_session) == 1


def test_get_enquiry_returns_the_saved_record(client):
    created = client.post("/enquiries", json={"text": "Pothole outside the library."}).json()
    response = client.get(f"/enquiries/{created['id']}")
    assert response.status_code == 200
    assert response.json() == created


def test_whitespace_only_is_rejected_and_saves_nothing(client, db_session):
    response = client.post("/enquiries", json={"text": "   "})
    assert response.status_code == 422
    assert count_rows(db_session) == 0


def test_empty_text_is_rejected_and_saves_nothing(client, db_session):
    response = client.post("/enquiries", json={"text": ""})
    assert response.status_code == 422
    assert count_rows(db_session) == 0


def test_missing_text_field_is_rejected(client, db_session):
    response = client.post("/enquiries", json={})
    assert response.status_code == 422
    assert count_rows(db_session) == 0


def test_text_over_limit_is_rejected_and_saves_nothing(client, db_session):
    response = client.post("/enquiries", json={"text": "a" * 2001})
    assert response.status_code == 422
    assert count_rows(db_session) == 0


def test_text_at_exact_limit_is_accepted(client, db_session):
    response = client.post("/enquiries", json={"text": "a" * 2000})
    assert response.status_code == 201
    assert count_rows(db_session) == 1


def test_unknown_id_returns_404(client):
    response = client.get(f"/enquiries/{UNKNOWN_ID}")
    assert response.status_code == 404


def test_malformed_id_returns_422(client):
    response = client.get("/enquiries/not-a-uuid")
    assert response.status_code == 422
