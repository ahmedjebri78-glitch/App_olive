# OliveShield AI — Intelligent Olive Farm Monitoring & Disease Management Platform

**OliveShield AI** is a full-stack agricultural intelligence platform built with **Flutter (Material 3)** and **FastAPI (Python + SQLAlchemy)**, combining computer vision disease detection, agricultural RAG+LLM advisory, ESP32 IoT microclimate monitoring & simulation, UAV/drone canopy scouting, environmental disease risk estimation, and interactive OpenStreetMap orchard/tree mapping.

> **Scientific Integrity & Demo Mode Transparency**
> - **Demo Mode vs. Real Mode:** When PyTorch/ONNX weights, ESP32 sensors, MAVLink drones, or external LLM keys are not connected, all responses and UI badges explicitly mark `Demo Mode` / `Simulated`.
> - **Confidence ≠ Severity:** Model confidence (`%`) indicates classification probability only, never the percentage of the tree affected. Severity is reported as `"Not estimated"` unless a validated lesion-quantification model is active.
> - **Environmental Risk ≠ Confirmed Diagnosis:** Disease risk scores measure weather/microclimate favorability only and do not prove pathogen presence.
> - **Chatbot Safety:** The RAG+LLM assistant never fabricates pesticide dosages and recommends certified agronomists and lab verification when needed.

---

## 1. Repository Structure

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for the complete system diagram, 14-table ER database schema, API contracts, and GoRouter navigation tree:

- `backend/` — Modular FastAPI platform (`app/main.py`, `app/api/`, `app/models/`, `app/schemas/`, `app/services/`, `app/database/`, `app/ai_models/`, `app/knowledge_base/`, `tests/`)
- `mobile_app/` — Modular Flutter application (`lib/core/`, `lib/models/`, `lib/services/`, `lib/providers/`, `lib/widgets/`, `lib/features/`, `test/`)

---

## 2. Running the FastAPI Backend

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

- **Swagger UI:** `http://127.0.0.1:8000/docs`
- **Health Check:** `http://127.0.0.1:8000/health`
- **Run Backend Integration Tests:**
  ```powershell
  .\.venv\Scripts\python.exe -m pytest tests/test_api.py -v
  ```

### Connecting Production Hardware & AI Models
- **Database:** Set `DATABASE_URL=postgresql+psycopg2://...` in `.env` (defaults to SQLite `oliveshield_v2.db`).
- **ESP32 Ground Stations (HTTP):** `POST /api/sensors/measurements` with `station_id`, `farm_id`, `temperature`, `humidity`, `soil_moisture`, `rainfall`, `leaf_wetness`, `soil_temperature`, `wind_speed`, `timestamp`.
- **ESP32 Ground Stations (MQTT):** Install `paho-mqtt` and set `MQTT_ENABLED=true`, `MQTT_BROKER_HOST` in `.env`.
- **PyTorch / YOLO / ONNX Edge Vision:** Set `INFERENCE_MODE=cloud_pytorch` (or `edge_onnx`) and `MODEL_WEIGHTS_PATH=...` in `.env`. Use `GET /api/disease/edge-benchmark` and `app/ai_models/edge_benchmark.py` to benchmark ONNX latency and model size.
- **Live LLM Chatbot:** Set `LLM_PROVIDER=openai` and `LLM_API_KEY=...` in `.env`.

---

## 3. Running the Flutter Mobile App

```bash
cd mobile_app
flutter pub get
flutter analyze
flutter test
flutter run
```

- **Default Language:** French (`fr`), switchable in **Settings** to Arabic (`ar`, with full RTL layout) or English (`en`).
- **Demo Mode:** Tap **Entrer en Mode Démo / Enter Demo Mode** on the Login screen to explore every feature immediately—even if the backend is offline—or start the FastAPI backend for live SQLite/PostgreSQL persistence across all 18 screens.

---

## 4. Hackathon Demo Scenarios

1. **AI Leaf Disease Scan:** Open **Scan** → pick **Peacock Spot** (or upload a photo) → inspect **Diagnosis Details** showing `87.4%` confidence, `Not estimated` severity, highlighted lesion regions, and click **Ask AI About This Result**.
2. **ESP32 Microclimate Simulation → Risk Escalation:** Open **Farm → Monitoring** → select **High Humidity** or **Low Soil Moisture** → observe live simulated sensor updates, abnormal alerts in **Notifications**, and updated score in **Risk Prediction**.
3. **Interactive Orchard Map & Tree Tracking:** Open **Farm → Farm Map** → tap `OL-001` → open **Olive Tree Details** → add a manual field observation.
4. **Multilingual RAG Chatbot:** Open **AI Assistant** → ask in French, Arabic, or English (including asking for a pesticide dosage to verify the safety guardrail).
5. **UAV Drone Scouting:** Open **Farm → Drone Monitoring** → launch a simulated mission or analyze a drone image to view approximate non-RTK tree geolocation markers on the map.

---

## 5. Known Technical Limitations

- **Vision & Risk Models:** Without field-collected labeled olive pathology datasets and calibrated weights on disk, vision classification runs in transparent Demo Mode and environmental risk uses a rule-based baseline rather than a multi-year validated ML model.
- **Drone Geolocation:** Without RTK/PPK GPS and full camera intrinsics calibration, projected aerial tree coordinates are labeled as **Approximate**.
- **PDF Export:** Reports currently generate structured summaries and copyable Markdown ready for PDF rendering (`pdf` / `printing` package hook).
