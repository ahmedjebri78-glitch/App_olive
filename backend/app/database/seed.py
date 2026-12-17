"""Initial database seeding for Senya Demo Mode."""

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

    # 1. Knowledge Base documents: add new ones and refresh changed ones (keyed by doc_key)
    kb_path = Path(__file__).resolve().parent.parent / "knowledge_base" / "olive_knowledge_base.json"
    if kb_path.exists():
        docs = json.loads(kb_path.read_text(encoding="utf-8"))
        existing = {r.doc_key: r for r in db.query(AgriculturalKnowledgeDocument).all()}
        for d in docs:
            content = json.dumps(d, ensure_ascii=False)
            row = existing.get(d["doc_key"])
            if row is None:
                db.add(
                    AgriculturalKnowledgeDocument(
                        id=f"kb-{d['doc_key']}",
                        doc_key=d["doc_key"],
                        title=d["title"],
                        scientific_name=d.get("scientific_name", ""),
                        source=d["source"],
                        publication_date=d.get("publication_date", "2024"),
                        disease_category=d["disease_category"],
                        reference_url=d.get("reference_url", ""),
                        content_json=content,
                        keywords_json=json.dumps(d.get("keywords", []), ensure_ascii=False),
                    )
                )
            elif row.content_json != content:
                row.title = d["title"]
                row.content_json = content
                row.keywords_json = json.dumps(d.get("keywords", []), ensure_ascii=False)

    if db.query(Farm).count() > 0:
        db.commit()
        seed_demo_nodes(db)
        return

    # 2. Demo User
    demo_user = User(
        id="user-demo-01",
        full_name="Ahmed Jebri",
        email="ahmed.jebri@demo.local",
        password_hash=hash_password("oliveshield2026"),
        preferred_language="fr",
        farm_name="Oliveraie de Kalâa Kebira – Parcelle Nord",
        farm_location="Kalâa Kebira, Sousse, Tunisia",
        is_demo_user=True,
    )
    db.add(demo_user)

    # 3. Farms
    farms = [
        Farm(
            id="farm-sfax-01",
            owner_id=demo_user.id,
            name="Oliveraie de Kalâa Kebira – Parcelle Nord",
            region="Kalâa Kebira, Sousse, Tunisia",
            latitude=35.8724,
            longitude=10.5186,
            area_hectares=42.5,
            total_trees=1850,
            cultivar="Chemlali & Koroneiki",
            health_status="Moderate Attention",
            health_score=84,
            boundary_geojson=json.dumps([
                [35.8752, 10.5150],
                [35.8754, 10.5222],
                [35.8690, 10.5220],
                [35.8692, 10.5148],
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
            latitude=35.8738,
            longitude=10.5176,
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
            latitude=35.8732,
            longitude=10.5192,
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
            latitude=35.8720,
            longitude=10.5201,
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
            latitude=35.8704,
            longitude=10.5168,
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
            latitude=35.8714,
            longitude=10.5183,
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
            latitude=35.8743,
            longitude=10.5209,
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
            latitude=35.8741,
            longitude=10.5172,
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
            latitude=35.8718,
            longitude=10.5204,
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
            latitude=35.8696,
            longitude=10.5165,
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
        drone_name="Senya UAV-Alpha (Simulated)",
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
        last_latitude=35.8736,
        last_longitude=10.5182,
        started_at=now - timedelta(days=2, minutes=28),
        ended_at=now - timedelta(days=2),
        is_simulated=True,
        summary="Completed aerial RGB pass over 184 trees; flagged Northeast humid pocket (approx. coordinates) for ground leaf verification.",
    )
    mission2 = DroneMission(
        id="mission-uav-013",
        mission_code="UAV-013",
        farm_id="farm-sfax-01",
        drone_name="Senya UAV-Alpha (Simulated)",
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
        last_latitude=35.8730,
        last_longitude=10.5179,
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
            drone_latitude=35.8739,
            drone_longitude=10.5178,
            altitude_m=38.0,
            gimbal_pitch_deg=-75.0,
            camera_yaw_deg=42.0,
            rtk_available=False,
            estimated_tree_lat=35.8738,
            estimated_tree_lon=10.5176,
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
        latitude=35.8738,
        longitude=10.5176,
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
        latitude=35.8720,
        longitude=10.5201,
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
            latitude=35.8738,
            longitude=10.5176,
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
            latitude=35.8741,
            longitude=10.5172,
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
            latitude=35.8696,
            longitude=10.5165,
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
            latitude=35.8739,
            longitude=10.5178,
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
        title="Senya Agronomy Assistant",
    )
    db.add(conv)
    db.add(
        ChatbotMessage(
            id="msg-welcome-01",
            conversation_id=conv.id,
            role="assistant",
            content=(
                "Bonjour ! Je suis l'assistant agricole Senya. Posez-moi vos questions sur les maladies "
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
    seed_demo_nodes(db)


def seed_demo_nodes(db: Session, farm_id: str = "farm-sfax-01", count: int = 6) -> None:
    """Demo soil PCB nodes, each in the middle of 4 neighbouring trees, with a season of simulated readings
    and a simulated harvest, so the harvest report has something to compare.

    Only runs when no node exists at all, so the farmer's real nodes are never touched.
    """
    import math

    from app.models.db_models import HarvestRecord, PcbNode, PcbReading
    from app.services.node_service import DEMO_PROFILES, NodeService, ec_at_25, soil_pct

    if db.query(PcbNode).count() > 0:
        return
    trees = db.query(OliveTree).filter(OliveTree.farm_id == farm_id).order_by(OliveTree.tree_code.asc()).all()
    if len(trees) < 4:
        return

    def dist(a, b):
        return (a.latitude - b.latitude) ** 2 + (a.longitude - b.longitude) ** 2

    free = list(trees)
    now = utc_now()
    season = now.year if now.month >= 10 else now.year - 1
    start = datetime(season, 1, 1, 12, tzinfo=timezone.utc)
    days = max(1, (min(now, datetime(season, 12, 31, tzinfo=timezone.utc)) - start).days)
    # Oil per tree (litres) lost by each profile: dry, salty, wet+humid zones give less.
    profile_factor = [1.0, 0.68, 0.72, 0.78, 0.93, 0.6]
    profile_oil_yield = [21.0, 18.5, 19.0, 16.0, 20.0, 17.0]  # litres per 100 kg of olives
    tree_node: dict[str, int] = {}

    for i in range(count):
        if len(free) < 4:
            break
        seed = free[0]
        group = sorted(free, key=lambda t: dist(seed, t))[:4]
        for t in group:
            free.remove(t)
            tree_node[t.id] = i
        code = f"PCB-{i + 1:02d}"
        node = PcbNode(
            id=f"node-demo-{i + 1:02d}",
            node_code=code,
            farm_id=farm_id,
            name=f"Node {code}",
            latitude=sum(t.latitude for t in group) / 4,
            longitude=sum(t.longitude for t in group) / 4,
            tree_ids_json=json.dumps([t.id for t in group]),
            last_seen_at=now,
        )
        db.add(node)
        moist0, ec0, extra_t, rh0 = DEMO_PROFILES[i % len(DEMO_PROFILES)]

        def reading(at: datetime, key: str, hour_shift: float = 0.0) -> PcbReading:
            doy = at.timetuple().tm_yday
            summer = max(0.0, math.sin((doy - 80) / 365 * 2 * math.pi))  # 0 in winter, 1 mid-summer
            adc = int(max(0, min(4095, moist0 + 280 * summer + 60 * math.sin(doy / 9) + hour_shift)))
            soil_t = round(11 + 17 * summer + extra_t + 1.5 * math.sin(doy / 5), 1)
            air_t = round(12 + 21 * summer + 3 * math.sin(doy / 4), 1)
            rh = round(max(20, min(98, rh0 + 18 * (1 - summer) - 10 * summer + 5 * math.sin(doy / 6))), 0)
            ec = round((ec0 + 250 * summer) / 4095 * 8.0, 2)
            return PcbReading(
                id=f"pcbr-demo-{i + 1:02d}-{key}",
                node_id=node.id,
                farm_id=farm_id,
                soil_moisture_adc=adc,
                soil_moisture_pct=soil_pct(adc, 3000, 1300),
                soil_temperature_c=soil_t,
                ec_adc=int(ec0 + 250 * summer),
                ec_ms_cm=ec,
                ec25_ms_cm=ec_at_25(ec, soil_t),
                air_temperature_c=air_t,
                air_humidity_pct=rh,
                is_simulated=True,
                recorded_at=at,
            )

        for d in range(days):  # one reading per day for the season
            db.add(reading(start + timedelta(days=d), f"d{d:03d}"))
        for h in range(24, -1, -1):  # hourly over the last day
            db.add(reading(now - timedelta(hours=h), f"h{h:02d}", hour_shift=(24 - h) * 5))

    # Simulated harvest: each tree's oil depends on its zone's conditions (+/- a little per tree).
    harvest_day = datetime(season, 11, 25, 9, tzinfo=timezone.utc)
    for t in trees:
        idx = tree_node.get(t.id)
        factor = profile_factor[idx % len(profile_factor)] if idx is not None else 0.85
        oil_yield = profile_oil_yield[idx % len(profile_oil_yield)] if idx is not None else 18.0
        jitter = 1 + ((int(hashlib.sha256(t.id.encode()).hexdigest()[:4], 16) % 17) - 8) / 100
        olives = round(62 * factor * jitter / (oil_yield / 20.0), 1)
        db.add(
            HarvestRecord(
                id=f"harvest-demo-{t.id}",
                farm_id=farm_id,
                tree_id=t.id,
                season=season,
                harvest_date=harvest_day,
                olives_kg=olives,
                oil_liters=round(olives * oil_yield / 100, 1),
                notes="",
                is_simulated=True,
            )
        )
    db.commit()
    for node in db.query(PcbNode).filter(PcbNode.farm_id == farm_id).all():
        latest = NodeService._latest(db, node.id)
        node.status, _ = NodeService.analyse(node, latest, None)
    db.commit()
