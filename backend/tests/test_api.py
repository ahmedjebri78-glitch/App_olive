"""Comprehensive API integration tests for OliveShield AI backend."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from app.main import create_app


@pytest.fixture(scope="module")
def client():
    app = create_app()
    with TestClient(app) as c:
        yield c


def test_health_endpoint(client: TestClient):
    resp = client.get("/health")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    assert body["docs"] == "/docs"


def test_auth_demo_login_and_register_flow(client: TestClient):
    demo = client.post("/api/auth/demo-login")
    assert demo.status_code == 200
    demo_body = demo.json()
    assert demo_body["user"]["is_demo_user"] is True
    assert demo_body["access_token"]

    me = client.get("/api/auth/me", headers={"Authorization": f"Bearer {demo_body['access_token']}"})
    assert me.status_code == 200
    assert me.json()["preferred_language"] == "fr"

    reg = client.post(
        "/api/auth/register",
        json={
            "full_name": "Amina Trabelsi",
            "email": "amina.test@oliveshield.local",
            "password": "securepassword123",
            "preferred_language": "ar",
            "farm_name": "Oliviers Kairouan",
            "farm_location": "Kairouan, Tunisia",
        },
    )
    assert reg.status_code in (200, 400)
    if reg.status_code == 200:
        token = reg.json()["access_token"]
        profile = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
        assert profile.status_code == 200
        assert profile.json()["full_name"] == "Amina Trabelsi"


def test_farms_map_and_trees_crud(client: TestClient):
    farms = client.get("/api/farms")
    assert farms.status_code == 200
    assert len(farms.json()) >= 3

    map_resp = client.get("/api/farms/map?farm_id=farm-sfax-01")
    assert map_resp.status_code == 200
    map_data = map_resp.json()
    assert len(map_data["trees"]) >= 5
    assert len(map_data["stations"]) >= 3

    create_tree = client.post(
        "/api/trees",
        json={
            "farm_id": "farm-sfax-01",
            "latitude": 34.8129,
            "longitude": 10.7195,
            "cultivar": "Chemlali",
            "health_status": "Needs Inspection",
            "notes": "Test registration from pytest",
        },
    )
    assert create_tree.status_code == 200
    new_tree_id = create_tree.json()["id"]

    note_resp = client.post(
        f"/api/trees/{new_tree_id}/notes",
        json={"note": "Checked lower shaded leaves."},
    )
    assert note_resp.status_code == 200
    assert "Checked lower shaded leaves." in note_resp.json()["notes"]

    detail_resp = client.get(f"/api/trees/{new_tree_id}")
    assert detail_resp.status_code == 200
    assert detail_resp.json()["tree"]["id"] == new_tree_id


def test_disease_analyze_scientific_integrity(client: TestClient):
    resp = client.post(
        "/api/disease/analyze",
        data={
            "farm_id": "farm-sfax-01",
            "tree_id": "tree-ol-001",
            "plant_part": "leaf",
            "demo_sample_key": "peacock_spot",
            "farmer_observations": "Yellow halos on lower branches",
        },
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["predicted_disease"] == "Peacock Spot"
    assert body["estimated_severity"] == "Not estimated"
    assert body["is_demo_mode"] is True
    assert "NOT the percentage of the tree affected" in body["confidence_note"]
    assert len(body["affected_regions"]) > 0

    unknown = client.post(
        "/api/disease/analyze",
        data={"farm_id": "farm-sfax-01", "plant_part": "other", "demo_sample_key": "other_unknown"},
    )
    assert unknown.status_code == 200
    assert unknown.json()["is_unknown_class"] is True
    assert unknown.json()["is_uncertain"] is True


def test_disease_rejects_invalid_extension(client: TestClient):
    resp = client.post(
        "/api/disease/analyze",
        files={"file": ("malware.exe", b"not-an-image", "application/octet-stream")},
        data={"farm_id": "farm-sfax-01", "plant_part": "leaf"},
    )
    assert resp.status_code == 400


def test_sensors_ingest_simulate_and_history(client: TestClient):
    ingest = client.post(
        "/api/sensors/measurements",
        json={
            "station_id": "ST01",
            "farm_id": "farm-sfax-01",
            "temperature": 24.5,
            "humidity": 78.0,
            "soil_moisture": 42.0,
            "rainfall": 3.2,
            "leaf_wetness": 65.0,
            "soil_temperature": 21.8,
            "wind_speed": 9.0,
        },
    )
    assert ingest.status_code == 200
    assert ingest.json()["is_simulated"] is False

    sim = client.post(
        "/api/sensors/simulate",
        json={"farm_id": "farm-sfax-01", "scenario": "high_humidity"},
    )
    assert sim.status_code == 200
    assert sim.json()["is_simulated"] is True
    assert sim.json()["scenario_name"] == "high_humidity"

    hist_daily = client.get("/api/sensors/history?farm_id=farm-sfax-01&range=daily")
    assert hist_daily.status_code == 200
    assert len(hist_daily.json()["points"]) > 0

    hist_weekly = client.get("/api/sensors/history?farm_id=farm-sfax-01&range=weekly")
    assert hist_weekly.status_code == 200
    assert len(hist_weekly.json()["points"]) > 0


def test_drone_missions_and_approximate_geolocation(client: TestClient):
    dash = client.get("/api/drone/dashboard?farm_id=farm-sfax-01")
    assert dash.status_code == 200
    assert dash.json()["mavlink_ready"] is True

    mission = client.post(
        "/api/drone/missions",
        json={"farm_id": "farm-sfax-01", "parcel_name": "South Terrace", "altitude_m": 42.0},
    )
    assert mission.status_code == 200
    mid = mission.json()["id"]

    img = client.post(
        "/api/drone/images",
        data={
            "farm_id": "farm-sfax-01",
            "mission_id": mid,
            "altitude_m": "42.0",
            "gimbal_pitch_deg": "-70.0",
            "camera_yaw_deg": "25.0",
            "rtk_available": "false",
        },
    )
    assert img.status_code == 200
    assert "Approximate" in img.json()["geolocation_precision"]


def test_risk_assessment_disclaimer(client: TestClient):
    resp = client.post(
        "/api/risk/assessment",
        json={
            "farm_id": "farm-sfax-01",
            "temperature_c": 17.5,
            "humidity_pct": 85.0,
            "rainfall_mm_72h": 16.0,
            "leaf_wetness_hours": 10.5,
            "soil_moisture_pct": 33.0,
            "growth_stage": "flowering",
        },
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["risk_level"] in ("Low", "Moderate", "High", "Very High")
    assert "does NOT prove that a pathogen is present" in body["scientific_disclaimer"]


def test_chatbot_rag_multilingual_safety_and_history(client: TestClient):
    fr_resp = client.post(
        "/api/chatbot/message",
        json={"message": "Explique l'oeil de paon et quelle dose de pesticide appliquer ?", "farm_id": "farm-sfax-01"},
    )
    assert fr_resp.status_code == 200
    fr_body = fr_resp.json()
    assert fr_body["detected_language"] == "fr"
    assert len(fr_body["rag_sources"]) > 0
    assert "dosage" in fr_body["reply"].lower() or "conseiller" in fr_body["reply"].lower()

    ar_resp = client.post(
        "/api/chatbot/message",
        json={"message": "ما هي أعراض مرض عين الطاووس؟", "farm_id": "farm-sfax-01"},
    )
    assert ar_resp.status_code == 200
    assert ar_resp.json()["detected_language"] == "ar"

    hist = client.get("/api/chatbot/history?farm_id=farm-sfax-01")
    assert hist.status_code == 200
    assert len(hist.json()["messages"]) >= 4


def test_dashboard_alerts_history_and_reports(client: TestClient):
    assert client.get("/api/dashboard/overview?farm_id=farm-sfax-01").status_code == 200
    assert client.get("/api/alerts?farm_id=farm-sfax-01").status_code == 200
    assert client.get("/api/history?farm_id=farm-sfax-01").status_code == 200
    report = client.get("/api/reports/summary?farm_id=farm-sfax-01")
    assert report.status_code == 200
    assert "OliveShield AI Monitoring Report" in report.json()["markdown_report"]
