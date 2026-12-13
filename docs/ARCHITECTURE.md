# OliveShield AI — System Architecture & Technical Specification

**OliveShield AI** is a modular, full-stack smart agriculture platform for olive orchard monitoring, disease detection, IoT microclimate telemetry, UAV/drone scouting, environmental risk estimation, GPS parcel/tree mapping, and RAG-grounded multilingual agronomic assistance.

> **Scientific Integrity & Prototype Transparency Principles**
> 1. **Demo Mode vs. Real Mode:** When PyTorch/ONNX weights, live ESP32 telemetry, MAVLink drone feeds, or external LLM keys are not connected, every API response and UI screen explicitly flags `is_demo_mode: true` / `is_simulated: true`.
> 2. **Confidence ≠ Severity:** Model classification confidence (`0–100%`) measures class probability/certainty only, never the percentage of the tree affected. Where no validated severity quantification model is calibrated, the platform reports `"Not estimated"` rather than fabricating a severity percentage.
> 3. **Environmental Risk ≠ Confirmed Diagnosis:** Environmental risk scores quantify microclimate suitability (temperature, humidity, leaf wetness, rainfall, soil moisture) for pathogen development, never confirming pathogen presence.
> 4. **Chatbot Safety:** The RAG + LLM assistant refuses to fabricate pesticide dosages or chemical tank-mix prescriptions and recommends certified agronomists and laboratory confirmation when needed.

---

## 1. High-Level System Architecture

```text
┌───────────────────────────────────────────────────────────────────────────┐
│                  Flutter Mobile Application (Dart / Material 3)           │
│  Palette: #315C3B / #6D984B / #EAF2E5 / #F7F8F3                           │
│  Localization: French (Default) • Arabic (Full RTL) • English             │
│  State: Provider • Routing: GoRouter • Network: Dio • Maps: flutter_map   │
│  Charts: fl_chart • Camera / Image Picker • Local Storage                 │
│                                                                           │
│  5-Tab Navigation: Home | Scan | Farm | AI Assistant | Profile            │
│  18 Screens: Splash, Onboarding(3), Login, Register, Dashboard, Scan,       │
│  Diagnosis Details, Chatbot, IoT Monitoring, Risk Prediction, Drone,      │
│  Farm Map, Tree Details, History, Notifications, Reports, Settings,       │
│  Profile                                                                  │
└───────────────────────────────────┬───────────────────────────────────────┘
                                    │ HTTPS / REST (JSON + Multipart + JWT)
                                    ▼
┌───────────────────────────────────────────────────────────────────────────┐
│                      FastAPI Backend (`backend/app/`)                     │
│  Pydantic v2 • SQLAlchemy 2.0 ORM • SQLite (Demo) / PostgreSQL (Prod)     │
│                                                                           │
│  API Routers (`/api/*`):                                                  │
│  • auth.py      (/api/auth/register, /login, /me, /profile)               │
│  • farms.py     (/api/farms, /farms/map, /dashboard/overview, /reports)   │
│  • trees.py     (/api/trees, /trees/{id}, /trees/{id}/history, /notes)    │
│  • disease.py   (/api/disease/analyze, /disease/catalog)                  │
│  • sensors.py   (/api/sensors/measurements, /latest, /history, /simulate) │
│  • drone.py     (/api/drone/missions, /drone/images, /drone/dashboard)    │
│  • risk.py      (/api/risk/assessment)                                    │
│  • chatbot.py   (/api/chatbot/message, /chatbot/history)                  │
│  • alerts.py    (/api/alerts, /alerts/{id}/read)                          │
│  • history.py   (/api/history, /history/{id})                             │
└───────────────┬───────────────────────────────┬───────────────────────────┘
                │                               │
                ▼                               ▼
┌───────────────────────────────┐ ┌─────────────────────────────────────────┐
│   AI & Analytical Services    │ │   IoT & UAV Edge Readiness              │
│ • VisionInferenceAdapter      │ │ • ESP32 HTTP POST / MQTT Bridge         │
│   (PyTorch/YOLO, ONNX, Demo)  │ │   (BME280, Soil Moisture, Rain, Leaf    │
│ • Edge Benchmark & ONNX Prep  │ │    Wetness, DS18B20, Anemometer)        │
│ • Environmental Risk Engine   │ │ • Drone Companion (Raspberry Pi) vs.    │
│ • RAG Retriever (14+ Docs)    │ │   Flight Controller (MAVLink Stub)      │
│ • LLM Service (OpenAI/Gemini  │ │ • Geolocation Service (GSD/Gimbal/RTK)  │
│   or Safe Multilingual Demo)  │ │                                         │
└───────────────────────────────┘ └─────────────────────────────────────────┘
```

---

## 2. Relational Database Schema (14 Tables)

All tables live in `backend/app/models/db_models.py` using SQLAlchemy ORM (compatible with both SQLite and PostgreSQL):

1. `users` (`id`, `full_name`, `email`, `password_hash`, `preferred_language`, `farm_name`, `farm_location`, `avatar_url`, `is_demo_user`, `created_at`, `updated_at`)
2. `farms` (`id`, `owner_id` FK→`users.id`, `name`, `region`, `latitude`, `longitude`, `area_hectares`, `total_trees`, `cultivar`, `health_status`, `health_score`, `boundary_geojson`, `created_at`)
3. `olive_trees` (`id`, `tree_code` e.g. `OL-001`, `farm_id` FK→`farms.id`, `latitude`, `longitude`, `cultivar`, `planting_year`, `health_status`, `last_inspection_at`, `latest_diagnosis`, `notes`, `is_simulated`, `created_at`)
4. `smart_stations` (`id`, `station_code` e.g. `ST01`, `farm_id` FK→`farms.id`, `name`, `zone_name`, `latitude`, `longitude`, `hardware_type`, `connection_status`, `battery_pct`, `last_seen_at`)
5. `sensor_measurements` (`id`, `station_id` FK→`smart_stations.id`, `farm_id` FK→`farms.id`, `temperature_c`, `humidity_pct`, `pressure_hpa`, `soil_moisture_pct`, `rainfall_mm`, `leaf_wetness_pct`, `leaf_wetness_hours`, `soil_temperature_c`, `wind_speed_kmh`, `solar_radiation_wm2`, `scenario_name`, `is_simulated`, `recorded_at`)
6. `drone_missions` (`id`, `mission_code`, `farm_id` FK→`farms.id`, `drone_name`, `flight_controller`, `companion_computer`, `status`, `battery_pct`, `altitude_m`, `images_collected`, `trees_analyzed`, `suspicious_trees_count`, `healthy_canopy_pct`, `stressed_canopy_pct`, `last_latitude`, `last_longitude`, `started_at`, `ended_at`, `is_simulated`, `summary`)
7. `drone_images` (`id`, `mission_id` FK→`drone_missions.id`, `farm_id` FK→`farms.id`, `filename`, `capture_timestamp`, `drone_latitude`, `drone_longitude`, `altitude_m`, `gimbal_pitch_deg`, `camera_yaw_deg`, `rtk_available`, `estimated_tree_lat`, `estimated_tree_lon`, `geolocation_precision`, `detected_issue`, `confidence_percent`, `is_suspicious`, `zones_json`, `is_simulated`)
8. `disease_analyses` (`id`, `farm_id` FK→`farms.id`, `tree_id` FK→`olive_trees.id` nullable, `user_id` FK→`users.id` nullable, `plant_part`, `image_filename`, `latitude`, `longitude`, `farmer_observations`, `predicted_class`, `scientific_name`, `confidence_percent`, `estimated_severity`, `is_uncertain`, `is_unknown_class`, `affected_regions_json`, `model_version`, `inference_mode`, `is_demo_mode`, `created_at`)
9. `disease_predictions` (`id`, `analysis_id` FK→`disease_analyses.id`, `class_label`, `probability_percent`, `rank`)
10. `risk_assessments` (`id`, `farm_id` FK→`farms.id`, `risk_score`, `risk_level`, `temperature_c`, `humidity_pct`, `rainfall_mm_72h`, `leaf_wetness_hours`, `soil_moisture_pct`, `growth_stage`, `primary_diseases_json`, `contributing_factors_json`, `forecast_json`, `recommendations_json`, `model_mode`, `is_demo_mode`, `created_at`)
11. `alerts` (`id`, `farm_id` FK→`farms.id`, `tree_id` FK→`olive_trees.id` nullable, `station_id` FK→`smart_stations.id` nullable, `title`, `description`, `category`, `severity`, `latitude`, `longitude`, `recommended_action`, `is_read`, `is_simulated`, `created_at`)
12. `chatbot_conversations` (`id`, `user_id` FK→`users.id` nullable, `farm_id` FK→`farms.id`, `title`, `created_at`, `updated_at`)
13. `chatbot_messages` (`id`, `conversation_id` FK→`chatbot_conversations.id`, `role`, `content`, `language`, `rag_sources_json`, `context_snapshot_json`, `is_demo_mode`, `created_at`)
14. `agricultural_knowledge_documents` (`id`, `doc_key`, `title`, `scientific_name`, `source`, `publication_date`, `disease_category`, `reference_url`, `content_json`, `keywords_json`, `created_at`)

---

## 3. REST API Contract Summary

All routes are documented automatically via OpenAPI/Swagger at `/docs` and `/redoc`.

- **Auth & Profile:** `POST /api/auth/register`, `POST /api/auth/login`, `POST /api/auth/demo-login`, `GET /api/auth/me`, `PATCH /api/auth/profile`
- **Farms & Dashboard:** `GET /api/farms`, `GET /api/farms/map`, `GET /api/farms/{farm_id}`, `GET /api/dashboard/overview`, `GET /api/reports/summary`
- **Olive Trees:** `GET /api/trees`, `POST /api/trees`, `GET /api/trees/{tree_id}`, `POST /api/trees/{tree_id}/notes`, `GET /api/trees/{tree_id}/history`
- **AI Disease Detection:** `GET /api/disease/catalog`, `POST /api/disease/analyze`
- **IoT Sensors & Simulator:** `POST /api/sensors/measurements`, `GET /api/sensors/latest`, `GET /api/sensors/history`, `POST /api/sensors/simulate`
- **Drone Monitoring:** `GET /api/drone/dashboard`, `GET /api/drone/missions`, `POST /api/drone/missions`, `POST /api/drone/images`
- **Disease Risk Estimation:** `GET /api/risk/assessment`, `POST /api/risk/assessment`
- **RAG Chatbot:** `POST /api/chatbot/message`, `GET /api/chatbot/history`, `DELETE /api/chatbot/history`
- **Alerts & History:** `GET /api/alerts`, `POST /api/alerts/{alert_id}/read`, `GET /api/history`, `GET /api/history/{record_id}`

---

## 4. Flutter Navigation Architecture (`GoRouter`)

- **Pre-Auth Flow:** `/splash` → `/onboarding` (3 slides) → `/login` / `/register` (with instant Demo Mode entry)
- **Main Shell (`StatefulShellRoute` / 5 Bottom Navigation Tabs):**
  1. **Home** (`/home`): Dashboard Overview + Quick Actions → pushes `/scan`, `/chatbot`, `/farm-map`, `/monitoring`, `/alerts`, `/history`, `/reports`
  2. **Scan** (`/scan`): Camera/Gallery acquisition, quality guide, metadata form → pushes `/diagnosis/:id`
  3. **Farm** (`/farm`): Hub linking Farm Map (`/farm-map`), Olive Tree Registry & Details (`/trees/:id`), IoT Monitoring (`/monitoring`), Risk Prediction (`/risk`), Drone Monitoring (`/drone`)
  4. **AI Assistant** (`/assistant`): Context-aware OliveShield AI Chatbot with suggested prompts, RAG source badges, and conversation reset
  5. **Profile** (`/profile`): Farmer profile, quick access to Reports (`/reports`), History (`/history`), Notifications (`/alerts`), and Settings (`/settings` — FR/AR/EN language, RTL switch, Demo Mode, API URL test, Logout)
