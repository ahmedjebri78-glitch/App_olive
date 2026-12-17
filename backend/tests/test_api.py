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


def test_soil_node_create_ingest_and_problems(client: TestClient):
    code = "TEST-NODE-01"
    client.delete(f"/api/nodes/{code}")  # leftover from an interrupted run
    created = client.post(
        "/api/nodes",
        json={"farm_id": "farm-sfax-01", "node_code": code, "latitude": 35.8724, "longitude": 10.5186},
    )
    assert created.status_code == 201
    assert created.json()["status"] == "unknown"
    try:
        # Very dry and salty soil, humid air under the trees.
        r = client.post(
            "/api/nodes/readings",
            json={
                "node_code": code,
                "soil_moisture_adc": 2950,
                "ec_adc": 3500,
                "soil_temperature_c": 21.0,
                "air_temperature_c": 18.0,
                "air_humidity_pct": 90.0,
            },
        )
        assert r.status_code == 200
        body = r.json()
        assert body["latest"]["soil_moisture_pct"] < 10
        assert body["latest"]["is_simulated"] is False
        # EC 3500/4095 x 8 = 6.84 mS/cm at 21 °C -> 7.43 at 25 °C (about 2 % per °C)
        assert body["latest"]["ec_ms_cm"] == 6.84
        assert body["latest"]["ec25_ms_cm"] == 7.43
        codes = {p["code"] for p in body["problems"]}
        assert {"dry_soil", "high_salinity", "fungal_local"} <= codes
        assert "battery_pct" not in body["latest"]
        assert body["status"] == "critical"

        unknown = client.post("/api/nodes/readings", json={"node_code": "NOPE", "soil_moisture_adc": 2000})
        assert unknown.status_code == 404

        hist = client.get(f"/api/nodes/{code}/history")
        assert hist.status_code == 200 and len(hist.json()["points"]) == 1

        overview = client.get("/api/nodes?farm_id=farm-sfax-01")
        assert overview.status_code == 200
        assert any(n["node_code"] == code for n in overview.json()["nodes"])
    finally:
        assert client.delete(f"/api/nodes/{code}").status_code == 204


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
    reply = fr_body["reply"].lower()
    assert "dosage" in reply or "conseiller" in reply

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
    assert "Senya Monitoring Report" in report.json()["markdown_report"]


def test_chatbot_greeting_is_small_talk_and_scan_explanation(client: TestClient):
    from app.services.chatbot_service import ChatbotService

    for greeting in ("Bonjour", "hello, how are you?", "عسلامة لاباس؟", "3aslema labes"):
        assert ChatbotService.is_small_talk(greeting), greeting
    for question in ("Bonjour, mon olivier a des taches", "chnowa na3mel lel zitouna?", "What is peacock spot?"):
        assert not ChatbotService.is_small_talk(question), question

    hello = client.post("/api/chatbot/message", json={"message": "Bonjour", "farm_id": "farm-sfax-01"})
    assert hello.status_code == 200
    assert hello.json()["context_used"] == {}  # no farm dump on a simple greeting

    scan = client.post(
        "/api/disease/analyze",
        data={"farm_id": "farm-sfax-01", "plant_part": "leaf", "demo_sample_key": "peacock_spot"},
    )
    assert scan.status_code == 200
    explained = client.post(
        "/api/chatbot/explain-scan", json={"analysis_id": scan.json()["analysis_id"], "language": "fr"}
    )
    assert explained.status_code == 200
    assert len(explained.json()["explanation"]) > 40
    assert client.post("/api/chatbot/explain-scan", json={"analysis_id": "nope"}).status_code == 404


def test_harvest_report_ranks_zones_and_explains(client: TestClient):
    seasons = client.get("/api/harvest/seasons?farm_id=farm-sfax-01").json()
    assert seasons, "the demo farm has a simulated harvest"
    report = client.get(f"/api/harvest/report?farm_id=farm-sfax-01&season={seasons[0]}&lang=fr&ai=false")
    assert report.status_code == 200
    body = report.json()
    assert body["is_simulated"] is True
    zones = body["zones"]
    assert zones[0]["rank"] == 1 and body["best_zone"]
    weaker = [z for z in zones if z["reasons"]]
    assert weaker, "weaker zones get reasons"
    codes = {r["code"] for z in weaker for r in z["reasons"]}
    assert codes & {"dry_soil", "salinity", "wet_soil", "fungal", "low_oil_content", "no_data"}
    assert "# Rapport de récolte" in body["markdown"]

    bad = client.put("/api/harvest", json={"farm_id": "farm-sfax-01", "season": 2030,
                                            "entries": [{"tree_id": "nope", "olives_kg": 10, "oil_liters": 2}]})
    assert bad.status_code == 404
    assert client.get("/api/harvest/report?farm_id=farm-sfax-01&season=2031&ai=false").status_code == 404


def test_harvest_plan_brings_weak_trees_to_target(client: TestClient):
    season = client.get("/api/harvest/seasons?farm_id=farm-sfax-01").json()[0]
    body = client.get(f"/api/harvest/report?farm_id=farm-sfax-01&season={season}&lang=en&ai=false").json()
    assert 0 < body["uniformity_pct"] <= 100
    assert body["target_oil_per_tree_l"] > 0 and body["potential_gain_l"] > 0
    plans = body["plans"]
    assert plans and all(p["level_pct"] < 90 and p["gap_liters"] > 0 and p["items"] for p in plans)
    codes = {i["code"] for p in plans for i in p["items"]}
    assert codes & {"water", "salinity", "drainage", "fungal", "harvest_timing"}
    assert "Plan to bring every tree" in body["markdown"]
