"""Initial database seeding for OliveShield AI Demo Mode."""

from __future__ import annotations

import hashlib
import json
import secrets
from datetime import datetime, timedelta, timezone
from pathlib import Path

from sqlalchemy.orm import Session

from app.models.db_models import (
    AgriculturalKnowledgeDocument,
    Alert,
    ChatbotConversation,
    ChatbotMessage,
    DiseaseAnalysis,
    DiseasePrediction,
    DroneImage,
    DroneMission,
    Farm,
    OliveTree,
    RiskAssessment,
    SensorMeasurement,
    SmartStation,
    User,
)


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def hash_password(password: str) -> str:
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 120_000).hex()
    return f"pbkdf2_sha256${salt}${digest}"


def verify_password(password: str, stored_hash: str) -> bool:
    try:
        scheme, salt, digest = stored_hash.split("$", 2)
        if scheme != "pbkdf2_sha256":
            return False
        candidate = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 120_000).hex()
        return secrets.compare_digest(candidate, digest)
    except Exception:
        return False


def seed_database(db: Session) -> None:
    """Populate relational tables with realistic demo farm data if empty."""
    now = utc_now()

    # 1. Knowledge Base documents (sync if missing)
    kb_path = Path(__file__).resolve().parent.parent / "knowledge_base" / "olive_knowledge_base.json"
    if kb_path.exists() and db.query(AgriculturalKnowledgeDocument).count() == 0:
        docs = json.loads(kb_path.read_text(encoding="utf-8"))
        for idx, d in enumerate(docs):
            db.add(
                AgriculturalKnowledgeDocument(
                    id=f"kb-doc-{idx + 1:03d}",
                    doc_key=d["doc_key"],
                    title=d["title"],
                    scientific_name=d.get("scientific_name", ""),
                    source=d["source"],
                    publication_date=d.get("publication_date", "2024"),
                    disease_category=d["disease_category"],
                    reference_url=d.get("reference_url", ""),
                    content_json=json.dumps(d, ensure_ascii=False),
                    keywords_json=json.dumps(d.get("keywords", []), ensure_ascii=False),
                )
            )

    if db.query(Farm).count() > 0:
        db.commit()
        return

    # 2. Demo User
    demo_user = User(
        id="user-demo-01",
        full_name="Karim Ben Salah",
        email="karim.oliveshield@demo.local",
        password_hash=hash_password("oliveshield2026"),
        preferred_language="fr",
        farm_name="Domaine El Zeitoun – Parcelle Nord",
        farm_location="Sfax, Tunisia",
        is_demo_user=True,
    )
    db.add(demo_user)

    # 3. Farms
    farms = [
        Farm(
            id="farm-sfax-01",
            owner_id=demo_user.id,
            name="Domaine El Zeitoun – Parcelle Nord",
            region="Sfax Coastal Belt, Tunisia",
            latitude=34.8124,
            longitude=10.7186,
            area_hectares=42.5,
            total_trees=1850,
            cultivar="Chemlali & Koroneiki",
            health_status="Moderate Attention",
            health_score=84,
            boundary_geojson=json.dumps([
                [34.8152, 10.7150],
                [34.8154, 10.7222],
                [34.8090, 10.7220],
                [34.8092, 10.7148],
            ]),
            is_simulated=True,
        ),
        Farm(
            id="farm-meknes-02",
            name="Atlas Olive Terraces",
            owner_id=demo_user.id,
            region="Meknes Foothills, Morocco",
            latitude=33.8935,
            longitude=-5.5473,
            area_hectares=28.0,
            total_trees=1240,
            cultivar="Picholine Marocaine",
            health_status="Good",
            health_score=92,
            boundary_geojson=json.dumps([
                [33.8960, -5.5505],
                [33.8961, -5.5442],
                [33.8910, -5.5445],
                [33.8912, -5.5508],
            ]),
            is_simulated=True,
        ),
        Farm(
            id="farm-jaen-03",
            owner_id=demo_user.id,
            name="Sierra Olivar Cooperative",
            region="Jaen Highlands, Spain",
            latitude=37.7796,
            longitude=-3.7849,
            area_hectares=65.0,
            total_trees=3100,
            cultivar="Picual",
            health_status="Good",
            health_score=89,
            boundary_geojson=json.dumps([
                [37.7824, -3.7890],
                [37.7822, -3.7805],
                [37.7768, -3.7808],
                [37.7770, -3.7892],
            ]),
            is_simulated=True,
        ),
    ]
    db.add_all(farms)

    # 4. Individual Olive Trees (OL-001..OL-010)
    trees = [
        OliveTree(
            id="tree-ol-001",
            tree_code="OL-001",
            farm_id="farm-sfax-01",
            latitude=34.8138,
            longitude=10.7176,
            cultivar="Chemlali",
            planting_year=2008,
            health_status="Suspected Disease",
            last_inspection_at=now - timedelta(hours=5),
            latest_diagnosis="Peacock Spot - Possible (Demo)",
            notes="Lower shaded branches show circular dark spots with yellow halos after recent coastal humidity.",
            is_simulated=True,
        ),
        OliveTree(
            id="tree-ol-002",
            tree_code="OL-002",
            farm_id="farm-sfax-01",
            latitude=34.8132,
            longitude=10.7192,
            cultivar="Chemlali",
            planting_year=2008,
            health_status="Needs Inspection",
            last_inspection_at=now - timedelta(days=1),
            latest_diagnosis="Drone canopy vigor anomaly flagged",
            notes="Adjacent to OL-001 in North-A humid depression; schedule ground leaf check.",
            is_simulated=True,
        ),
        OliveTree(
            id="tree-ol-003",
            tree_code="OL-003",
            farm_id="farm-sfax-01",
            latitude=34.8120,
            longitude=10.7201,
            cultivar="Koroneiki",
            planting_year=2014,
            health_status="Healthy",
            last_inspection_at=now - timedelta(days=3),
            latest_diagnosis="Healthy Leaf",
            notes="Good canopy aeration after spring pruning.",
            is_simulated=True,
        ),
        OliveTree(
            id="tree-ol-004",
            tree_code="OL-004",
            farm_id="farm-sfax-01",
            latitude=34.8104,
            longitude=10.7168,
            cultivar="Chemlali",
            planting_year=2010,
            health_status="Needs Inspection",
            last_inspection_at=now - timedelta(days=2),
            latest_diagnosis="Water stress watch (low soil moisture nearby)",
            notes="Located near ST03 South Terrace where drip pressure is being checked.",
            is_simulated=True,
        ),
        OliveTree(
            id="tree-ol-005",
            tree_code="OL-005",
            farm_id="farm-sfax-01",
            latitude=34.8114,
            longitude=10.7183,
            cultivar="Koroneiki",
            planting_year=2016,
            health_status="Healthy",
            last_inspection_at=now - timedelta(days=4),
            latest_diagnosis="Healthy Leaf",
            notes="Strong new shoot growth.",
            is_simulated=True,
        ),
        OliveTree(
            id="tree-ol-006",
            tree_code="OL-006",
            farm_id="farm-sfax-01",
            latitude=34.8143,
            longitude=10.7209,
            cultivar="Chemlali",
            planting_year=2006,
            health_status="Suspected Disease",
            last_inspection_at=now - timedelta(days=2),
            latest_diagnosis="Cercosporiosis - Possible (Demo)",
            notes="Grayish underside dusting spotted on mature inner leaves.",
            is_simulated=True,
        ),
        OliveTree(
            id="tree-ol-101",
            tree_code="OL-101",
            farm_id="farm-meknes-02",
            latitude=33.8942,
            longitude=-5.5468,
            cultivar="Picholine Marocaine",
            planting_year=2012,
            health_status="Healthy",
            last_inspection_at=now - timedelta(days=2),
            latest_diagnosis="Healthy Leaf",
            notes="Upper terrace benchmark tree.",
            is_simulated=True,
        ),
        OliveTree(
            id="tree-ol-102",
            tree_code="OL-102",
            farm_id="farm-meknes-02",
            latitude=33.8926,
            longitude=-5.5484,
            cultivar="Picholine Marocaine",
            planting_year=2012,
            health_status="Needs Inspection",
            last_inspection_at=now - timedelta(days=5),
            latest_diagnosis="Olive Knot watch (old pruning scar)",
            notes="Monitor healed pruning wounds after winter rain.",
            is_simulated=True,
        ),
        OliveTree(
            id="tree-ol-201",
            tree_code="OL-201",
            farm_id="farm-jaen-03",
            latitude=37.7804,
            longitude=-3.7835,
            cultivar="Picual",
            planting_year=2005,
            health_status="Healthy",
            last_inspection_at=now - timedelta(days=1),
            latest_diagnosis="Healthy Leaf",
            notes="Picual east ridge reference tree.",
            is_simulated=True,
        ),
    ]
    db.add_all(trees)

    # 5. Smart Stations
    stations = [
        SmartStation(
            id="station-st01",
            station_code="ST01",
            farm_id="farm-sfax-01",
            name="North-A Weather & Soil Station",
            zone_name="Parcel North-A",
            latitude=34.8141,
            longitude=10.7172,
            connection_status="simulated",
            battery_pct=96,
            last_seen_at=now - timedelta(minutes=2),
        ),
        SmartStation(
            id="station-st02",
            station_code="ST02",
            farm_id="farm-sfax-01",
            name="Central Valley Canopy Node",
            zone_name="Central Valley",
            latitude=34.8118,
            longitude=10.7204,
            connection_status="simulated",
            battery_pct=91,
            last_seen_at=now - timedelta(minutes=3),
        ),
        SmartStation(
            id="station-st03",
            station_code="ST03",
            farm_id="farm-sfax-01",
            name="South Terrace Drip Node",
            zone_name="South Terrace",
            latitude=34.8096,
            longitude=10.7165,
            connection_status="simulated",
            battery_pct=84,
            last_seen_at=now - timedelta(minutes=5),
        ),
        SmartStation(
            id="station-st04",
            station_code="ST04",
            farm_id="farm-meknes-02",
            name="Upper Terrace Station",
            zone_name="Upper Terrace",
            latitude=33.8950,
            longitude=-5.5458,
            connection_status="simulated",
            battery_pct=94,
            last_seen_at=now - timedelta(minutes=4),
        ),
        SmartStation(
            id="station-st05",
            station_code="ST05",
            farm_id="farm-jaen-03",
            name="Picual East Ridge Station",
            zone_name="East Ridge",
            latitude=37.7811,
            longitude=-3.7822,
            connection_status="simulated",
            battery_pct=89,
            last_seen_at=now - timedelta(minutes=4),
        ),
    ]
    db.add_all(stations)

    # 6. Simulated 7-day + 24h sensor measurements
    temp_offsets = [-3.0, -3.5, -2.5, -1.0, 1.5, 4.0, 5.5, 5.2, 3.6, 1.5, -0.6, -2.0]
    hum_offsets = [13.0, 15.0, 14.0, 9.0, 1.0, -8.0, -15.0, -16.0, -9.0, -1.0, 7.0, 11.0]
    for fid, st_id, base_t, base_sm in [
        ("farm-sfax-01", "station-st01", 17.8, 30.2),
        ("farm-meknes-02", "station-st04", 16.2, 33.4),
        ("farm-jaen-03", "station-st05", 15.4, 28.9),
    ]:
        # 7 days (every 12h) + last 24h (every 2h)
        for day_idx in range(7, 0, -1):
            ts = now - timedelta(days=day_idx)
            db.add(
                SensorMeasurement(
                    id=f"meas-{fid}-d{day_idx}",
                    station_id=st_id,
                    farm_id=fid,
                    temperature_c=round(base_t + (day_idx % 3) - 0.8, 1),
                    humidity_pct=round(70.0 + (day_idx % 4) * 3.5, 1),
                    pressure_hpa=round(1013.5 + (day_idx % 5) * 0.8, 1),
                    soil_moisture_pct=round(base_sm - day_idx * 0.3, 1),
                    rainfall_mm=round(2.4 if day_idx in (2, 5) else 0.0, 1),
                    leaf_wetness_pct=round(62.0 if day_idx in (1, 2, 5) else 34.0, 1),
                    leaf_wetness_hours=round(8.2 if day_idx in (1, 2, 5) else 3.5, 1),
                    soil_temperature_c=round(base_t - 2.1, 1),
                    wind_speed_kmh=round(8.0 + (day_idx % 4) * 1.6, 1),
                    solar_radiation_wm2=round(460.0 - (day_idx % 3) * 45.0, 1),
                    scenario_name="normal",
                    is_simulated=True,
                    recorded_at=ts,
                )
            )
        for i in range(12):
            ts = now - timedelta(hours=(11 - i) * 2)
            rain = 1.2 if i in (1, 2, 10) else 0.0
            wet_h = round(9.2 if i >= 9 else (6.4 if i < 4 else 2.2), 1)
            db.add(
                SensorMeasurement(
                    id=f"meas-{fid}-h{i:02d}",
                    station_id=st_id,
                    farm_id=fid,
                    temperature_c=round(base_t + temp_offsets[i], 1),
                    humidity_pct=round(min(96.0, max(38.0, 74.0 + hum_offsets[i])), 1),
                    pressure_hpa=round(1014.0 - (0.4 if rain > 0 else 0.0), 1),
                    soil_moisture_pct=round(base_sm + (0.8 if rain > 0 else -0.1 * (i % 3)), 1),
                    rainfall_mm=rain,
                    leaf_wetness_pct=round(min(95.0, wet_h * 7.8), 1),
                    leaf_wetness_hours=wet_h,
                    soil_temperature_c=round(base_t - 1.8 + temp_offsets[i] * 0.25, 1),
                    wind_speed_kmh=round(7.4 + (i % 4) * 2.1, 1),
                    solar_radiation_wm2=round(max(0.0, 620.0 - abs(i - 6) * 95.0), 1),
                    scenario_name="high_humidity" if i == 11 and fid == "farm-sfax-01" else "normal",
                    is_simulated=True,
                    recorded_at=ts,
                )
            )

    # 7. Drone Missions & Drone Images
    mission1 = DroneMission(
        id="mission-uav-014",
        mission_code="UAV-014",
        farm_id="farm-sfax-01",
        drone_name="OliveShield UAV-Alpha (Simulated)",
        flight_controller="Pixhawk 6C / ArduPilot (MAVLink Ready)",
        companion_computer="Raspberry Pi 5 Edge Vision",
        parcel_name="North Grove Block A",
        status="completed",
        battery_pct=78,
        altitude_m=38.0,
        images_collected=36,
        trees_analyzed=184,
        suspicious_trees_count=14,
        healthy_canopy_pct=87.5,
        stressed_canopy_pct=12.5,
        last_latitude=34.8136,
        last_longitude=10.7182,
        started_at=now - timedelta(days=2, minutes=28),
        ended_at=now - timedelta(days=2),
        is_simulated=True,
        summary="Completed aerial RGB pass over 184 trees; flagged Northeast humid pocket (approx. coordinates) for ground leaf verification.",
    )
    mission2 = DroneMission(
        id="mission-uav-013",
        mission_code="UAV-013",
        farm_id="farm-sfax-01",
        drone_name="OliveShield UAV-Alpha (Simulated)",
        flight_controller="Pixhawk 6C / ArduPilot (MAVLink Ready)",
        companion_computer="Raspberry Pi 5 Edge Vision",
        parcel_name="North Grove Block A",
        status="completed",
        battery_pct=85,
        altitude_m=40.0,
        images_collected=34,
        trees_analyzed=184,
        suspicious_trees_count=9,
        healthy_canopy_pct=90.7,
        stressed_canopy_pct=9.3,
        last_latitude=34.8130,
        last_longitude=10.7179,
        started_at=now - timedelta(days=14, minutes=25),
        ended_at=now - timedelta(days=14),
        is_simulated=True,
        summary="Baseline autumn aerial scan.",
    )
    db.add_all([mission1, mission2])

    db.add(
        DroneImage(
            id="dimg-001",
            mission_id=mission1.id,
            farm_id="farm-sfax-01",
            filename="uav014_north_b2.jpg",
            capture_timestamp=now - timedelta(days=2, minutes=12),
            drone_latitude=34.8139,
            drone_longitude=10.7178,
            altitude_m=38.0,
            gimbal_pitch_deg=-75.0,
            camera_yaw_deg=42.0,
            rtk_available=False,
            estimated_tree_lat=34.8138,
            estimated_tree_lon=10.7176,
            geolocation_precision="Approximate (non-RTK gimbal + altitude projection)",
            detected_issue="Canopy Foliar Thinning / Possible Peacock Spot Zone",
            confidence_percent=79.4,
            is_suspicious=True,
            zones_json=json.dumps([
                {"zone_id": "Z-B2", "label": "Northeast Humid Pocket", "status": "Suspected Disease", "x": 0.54, "y": 0.18, "width": 0.32, "height": 0.28, "estimated_affected_trees": 14}
            ]),
            is_simulated=True,
        )
    )

    # 8. Initial Disease Analyses & Predictions
    scan1 = DiseaseAnalysis(
        id="scan-demo-001",
        farm_id="farm-sfax-01",
        tree_id="tree-ol-001",
        user_id=demo_user.id,
        plant_part="leaf",
        image_filename="ol001_peacock_demo.jpg",
        latitude=34.8138,
        longitude=10.7176,
        farmer_observations="Dark circular lesions visible on lower shaded canopy leaves.",
        predicted_class="Peacock Spot",
        scientific_name="Venturia oleagina",
        confidence_percent=87.4,
        estimated_severity="Not estimated",
        is_uncertain=False,
        is_unknown_class=False,
        affected_regions_json=json.dumps([
            {"label": "Peacock lesion + yellow halo", "x": 0.24, "y": 0.30, "width": 0.22, "height": 0.20, "intensity": 0.86},
            {"label": "Secondary necrotic ring", "x": 0.56, "y": 0.48, "width": 0.18, "height": 0.17, "intensity": 0.71},
        ]),
        recommendations_json=json.dumps([
            "Inspect 10–15 adjacent lower-canopy trees in Parcel North-A.",
            "Schedule dry-weather aeration pruning to lower leaf wetness duration.",
            "Consult a certified agronomist before selecting any approved protective program.",
        ]),
        env_snapshot_json=json.dumps({"Temp": "18.4°C", "Humidity": "81.5%", "Leaf Wetness": "9.2h"}),
        model_version="oliveshield-vision-demo-v1",
        inference_mode="demo",
        is_demo_mode=True,
        created_at=now - timedelta(hours=5),
    )
    scan2 = DiseaseAnalysis(
        id="scan-demo-002",
        farm_id="farm-sfax-01",
        tree_id="tree-ol-003",
        user_id=demo_user.id,
        plant_part="leaf",
        image_filename="ol003_healthy_demo.jpg",
        latitude=34.8120,
        longitude=10.7201,
        farmer_observations="Routine check on Koroneiki row.",
        predicted_class="Healthy Leaf",
        scientific_name="Olea europaea",
        confidence_percent=94.1,
        estimated_severity="Not estimated",
        is_uncertain=False,
        is_unknown_class=False,
        affected_regions_json="[]",
        recommendations_json=json.dumps([
            "Maintain weekly scouting and balanced drip irrigation.",
        ]),
        env_snapshot_json=json.dumps({"Temp": "20.1°C", "Humidity": "62.0%", "Leaf Wetness": "2.4h"}),
        model_version="oliveshield-vision-demo-v1",
        inference_mode="demo",
        is_demo_mode=True,
        created_at=now - timedelta(days=3),
    )
    db.add_all([scan1, scan2])
    db.add_all([
        DiseasePrediction(id="pred-001", analysis_id=scan1.id, class_label="Peacock Spot", probability_percent=87.4, rank=1),
        DiseasePrediction(id="pred-002", analysis_id=scan1.id, class_label="Cercosporiosis", probability_percent=8.2, rank=2),
        DiseasePrediction(id="pred-003", analysis_id=scan1.id, class_label="Healthy Leaf", probability_percent=4.4, rank=3),
        DiseasePrediction(id="pred-004", analysis_id=scan2.id, class_label="Healthy Leaf", probability_percent=94.1, rank=1),
    ])

    # 9. Initial Risk Assessment
    db.add(
        RiskAssessment(
            id="risk-demo-001",
            farm_id="farm-sfax-01",
            risk_score=74.5,
            risk_level="High",
            temperature_c=18.4,
            humidity_pct=81.5,
            rainfall_mm_72h=14.2,
            leaf_wetness_hours=9.2,
            soil_moisture_pct=30.2,
            growth_stage="flowering",
            primary_diseases_json=json.dumps(["Peacock Spot (Venturia oleagina)", "Cercosporiosis"]),
            contributing_factors_json=json.dumps([
                {"factor_name": "Relative Humidity", "current_value": "81.5%", "contribution_score": 93.0, "impact_level": "High", "explanation": "High relative humidity (>=80%) supports fungal spore germination."},
                {"factor_name": "Leaf Wetness Duration", "current_value": "9.2 h", "contribution_score": 87.0, "impact_level": "High", "explanation": "Prolonged leaf wetness (>=8h) favors foliar infection cycles."},
            ]),
            forecast_json=json.dumps([
                {"day_label": "Today", "risk_score": 74.5, "risk_level": "High", "expected_humidity_pct": 81.5, "expected_temp_c": 18.4},
                {"day_label": "+24h", "risk_score": 77.0, "risk_level": "High", "expected_humidity_pct": 83.0, "expected_temp_c": 18.0},
                {"day_label": "+48h", "risk_score": 71.0, "risk_level": "High", "expected_humidity_pct": 78.0, "expected_temp_c": 19.1},
                {"day_label": "+72h", "risk_score": 63.0, "risk_level": "High", "expected_humidity_pct": 72.0, "expected_temp_c": 20.2},
                {"day_label": "+96h", "risk_score": 56.0, "risk_level": "Moderate", "expected_humidity_pct": 66.0, "expected_temp_c": 21.0},
            ]),
            recommendations_json=json.dumps([
                "Inspect shaded lower-canopy leaves in Parcel North-A within 48 hours.",
                "Avoid evening canopy-wetting irrigation.",
            ]),
            model_mode="rule_based_baseline",
            is_demo_mode=True,
            created_at=now - timedelta(hours=3),
        )
    )

    # 10. Alerts covering categories
    alerts = [
        Alert(
            id="alert-001",
            farm_id="farm-sfax-01",
            tree_id="tree-ol-001",
            title="Suspected Disease Detected: Peacock Spot (OL-001)",
            description="[Demo Mode] Leaf analysis flagged Peacock Spot symptoms on tree OL-001 (87.4% model confidence; severity not estimated).",
            category="Suspected Disease Detected",
            severity="High",
            latitude=34.8138,
            longitude=10.7176,
            recommended_action="Inspect OL-001 and 10 adjacent trees visually; consult a local agronomist if symptoms are confirmed.",
            is_read=False,
            is_simulated=True,
            created_at=now - timedelta(hours=5),
        ),
        Alert(
            id="alert-002",
            farm_id="farm-sfax-01",
            station_id="station-st01",
            title="High Environmental Risk: Foliar Fungal Pressure",
            description="[Simulated Telemetry] High humidity (81.5%) and 9.2h leaf wetness at 18.4°C create favorable conditions for Peacock Spot.",
            category="High Environmental Risk",
            severity="High",
            latitude=34.8141,
            longitude=10.7172,
            recommended_action="Prioritize scouting in shaded lower canopies over the next 48 hours.",
            is_read=False,
            is_simulated=True,
            created_at=now - timedelta(hours=3),
        ),
        Alert(
            id="alert-003",
            farm_id="farm-sfax-01",
            station_id="station-st03",
            title="Low Soil Moisture in South Terrace (ST03)",
            description="[Simulated Telemetry] Station ST03 soil moisture dropped to 19.2% near OL-004.",
            category="Low Soil Moisture",
            severity="Warning",
            latitude=34.8096,
            longitude=10.7165,
            recommended_action="Inspect South Terrace drip emitters and schedule irrigation.",
            is_read=False,
            is_simulated=True,
            created_at=now - timedelta(hours=9),
        ),
        Alert(
            id="alert-004",
            farm_id="farm-sfax-01",
            title="Drone Inspection Completed (UAV-014)",
            description="[Simulated UAV] Flight UAV-014 analyzed 184 trees in North Grove Block A and flagged 14 trees in approximate Zone Z-B2.",
            category="Drone Inspection Completed",
            severity="Info",
            latitude=34.8139,
            longitude=10.7178,
            recommended_action="Review approximate drone markers on the Farm Map and run close-up leaf scans.",
            is_read=True,
            is_simulated=True,
            created_at=now - timedelta(days=2),
        ),
    ]
    db.add_all(alerts)

    # 11. Initial Chatbot Conversation
    conv = ChatbotConversation(
        id="conv-demo-01",
        user_id=demo_user.id,
        farm_id="farm-sfax-01",
        title="OliveShield Agronomy Assistant",
    )
    db.add(conv)
    db.add(
        ChatbotMessage(
            id="msg-welcome-01",
            conversation_id=conv.id,
            role="assistant",
            content=(
                "Bonjour ! Je suis l'assistant agricole OliveShield AI. Posez-moi vos questions sur les maladies "
                "de l'olivier (œil de paon, anthracnose, cercosporiose, tuberculose, verticilliose, Xylella), "
                "vos capteurs simulés ou votre dernière analyse IA."
            ),
            language="fr",
            rag_sources_json=json.dumps([]),
            context_snapshot_json=json.dumps({}),
            is_demo_mode=True,
        )
    )

    db.commit()
