"""Environmental disease risk estimation service (rule-based transparent baseline).

Important: Environmental suitability does NOT prove that a pathogen is present on the farm.
"""

from __future__ import annotations

import json
import uuid

from sqlalchemy.orm import Session

from app.config import get_settings
from app.models.db_models import RiskAssessment, utc_now
from app.schemas.api_schemas import (
    RiskAssessmentRequest,
    RiskAssessmentResponse,
    RiskFactorContribution,
    RiskForecastPoint,
    RiskLevel,
)
from app.services.notification_service import NotificationService


class RiskService:
    """Computes transparent environmental disease suitability indices."""

    def __init__(self) -> None:
        self.settings = get_settings()
        self.notifier = NotificationService()

    @staticmethod
    def _classify(score: float) -> RiskLevel:
        if score >= 80:
            return "Very High"
        if score >= 60:
            return "High"
        if score >= 35:
            return "Moderate"
        return "Low"

    def evaluate(self, db: Session, req: RiskAssessmentRequest, *, persist: bool = True) -> RiskAssessmentResponse:
        now = utc_now()
        assessment_id = f"risk-{uuid.uuid4().hex[:8]}"

        # 1. Humidity (0-26 pts)
        if req.humidity_pct >= 80:
            hum_pts = 24.0 + min(2.0, (req.humidity_pct - 80) * 0.1)
            hum_imp = "High"
            hum_exp = "High relative humidity (>=80%) supports fungal spore germination on foliage."
        elif req.humidity_pct >= 65:
            hum_pts = 14.0 + (req.humidity_pct - 65) * 0.65
            hum_imp = "Moderate"
            hum_exp = "Moderate humidity allows localized canopy dew overnight."
        else:
            hum_pts = max(2.5, req.humidity_pct * 0.18)
            hum_imp = "Low"
            hum_exp = "Drier air restricts foliar fungal spore germination."

        # 2. Leaf wetness duration (0-26 pts)
        if req.leaf_wetness_hours >= 8:
            wet_pts = 22.0 + min(4.0, (req.leaf_wetness_hours - 8) * 0.4)
            wet_imp = "High"
            wet_exp = "Prolonged leaf wetness (>=8h) favors Peacock Spot and Cercosporiosis infection windows."
        elif req.leaf_wetness_hours >= 4:
            wet_pts = 11.0 + (req.leaf_wetness_hours - 4) * 2.2
            wet_imp = "Moderate"
            wet_exp = "Moderate surface moisture duration provides partial infection windows."
        else:
            wet_pts = req.leaf_wetness_hours * 2.4
            wet_imp = "Low"
            wet_exp = "Short leaf wetness duration limits foliar pathogen establishment."

        # 3. Air temperature (0-18 pts)
        if 12.0 <= req.temperature_c <= 22.0:
            temp_pts = 17.0
            temp_imp = "High"
            temp_exp = "Mild temperature (12–22°C) matches optimal germination window for Venturia oleagina."
        elif 22.0 < req.temperature_c <= 28.0:
            temp_pts = 12.5
            temp_imp = "Moderate"
            temp_exp = "Warm weather can favor Anthracnose on ripening fruit when paired with rain."
        else:
            temp_pts = 5.0
            temp_imp = "Low"
            temp_exp = "Extreme heat or cold slows foliar fungal development."

        # 4. 72h Rainfall (0-16 pts)
        if req.rainfall_mm_72h >= 12.0:
            rain_pts = 14.5 + min(1.5, (req.rainfall_mm_72h - 12.0) * 0.05)
            rain_imp = "High"
            rain_exp = "Recent rainfall increases splash dispersal of spores and bacterial exudates."
        elif req.rainfall_mm_72h >= 3.0:
            rain_pts = 7.5 + (req.rainfall_mm_72h - 3.0) * 0.65
            rain_imp = "Moderate"
            rain_exp = "Light rainfall elevates canopy humidity and soil moisture."
        else:
            rain_pts = req.rainfall_mm_72h * 1.8
            rain_imp = "Low"
            rain_exp = "Minimal recent rainfall limits splash-borne spread."

        # 5. Soil moisture + Phenological stage + Prior observations (0-14 pts)
        soil_pts = 6.0 if req.soil_moisture_pct >= 42.0 else (2.5 if req.soil_moisture_pct >= 25.0 else 1.5)
        stage_weights = {
            "dormancy": 3.0,
            "budbreak": 6.0,
            "flowering": 7.5,
            "fruit_set": 6.5,
            "pit_hardening": 4.5,
            "veraison": 8.0,
            "harvest": 7.5,
        }
        stage_pts = stage_weights.get(req.growth_stage, 5.0)
        obs_pts = min(6.0, len(req.observed_diseases) * 3.0)

        total_score = round(min(98.0, hum_pts + wet_pts + temp_pts + rain_pts + soil_pts + stage_pts + obs_pts), 1)
        risk_level = self._classify(total_score)

        categories: list[str] = []
        if req.humidity_pct >= 70 and 10 <= req.temperature_c <= 23:
            categories.append("Peacock Spot (Venturia oleagina)")
            categories.append("Cercosporiosis")
        if req.growth_stage in ("veraison", "harvest") and req.rainfall_mm_72h >= 5:
            categories.append("Anthracnose (Colletotrichum spp.)")
        if req.rainfall_mm_72h >= 10:
            categories.append("Olive Knot wound-splash suitability")
        if req.soil_moisture_pct >= 42:
            categories.append("Verticillium / root-zone saturation watch")
        if not categories:
            categories.append("Low broad-spectrum foliar disease suitability")

        factors = [
            RiskFactorContribution(
                factor_name="Relative Humidity",
                current_value=f"{req.humidity_pct:.1f}%",
                contribution_score=round((hum_pts / 26.0) * 100, 1),
                impact_level=hum_imp,  # type: ignore[arg-type]
                explanation=hum_exp,
            ),
            RiskFactorContribution(
                factor_name="Leaf Wetness Duration",
                current_value=f"{req.leaf_wetness_hours:.1f} h",
                contribution_score=round((wet_pts / 26.0) * 100, 1),
                impact_level=wet_imp,  # type: ignore[arg-type]
                explanation=wet_exp,
            ),
            RiskFactorContribution(
                factor_name="Air Temperature",
                current_value=f"{req.temperature_c:.1f} °C",
                contribution_score=round((temp_pts / 18.0) * 100, 1),
                impact_level=temp_imp,  # type: ignore[arg-type]
                explanation=temp_exp,
            ),
            RiskFactorContribution(
                factor_name="72h Rainfall",
                current_value=f"{req.rainfall_mm_72h:.1f} mm",
                contribution_score=round((rain_pts / 16.0) * 100, 1),
                impact_level=rain_imp,  # type: ignore[arg-type]
                explanation=rain_exp,
            ),
            RiskFactorContribution(
                factor_name="Soil Moisture",
                current_value=f"{req.soil_moisture_pct:.1f}%",
                contribution_score=round((soil_pts / 6.0) * 100, 1),
                impact_level="High" if req.soil_moisture_pct >= 42 else "Low",
                explanation="High root-zone saturation can stress roots and favor soil-borne pathogens.",
            ),
        ]

        deltas = [0.0, 2.5, -2.5, -7.0, -10.5]
        labels = ["Today", "+24h", "+48h", "+72h", "+96h"]
        forecast: list[RiskForecastPoint] = []
        for lbl, d in zip(labels, deltas):
            f_score = round(min(98.0, max(10.0, total_score + d)), 1)
            forecast.append(
                RiskForecastPoint(
                    day_label=lbl,
                    risk_score=f_score,
                    risk_level=self._classify(f_score),
                    expected_humidity_pct=round(min(95.0, max(35.0, req.humidity_pct + d * 0.6)), 1),
                    expected_temp_c=round(req.temperature_c - d * 0.12, 1),
                )
            )

        actions = [
            "Inspect lower and shaded inner-canopy foliage in humid parcels over the next 48 hours.",
            "Avoid evening irrigation or canopy wetting while relative humidity stays elevated.",
            "Schedule dry-weather aeration pruning in dense blocks to shorten leaf wetness duration.",
            "Consult a certified regional agronomist before any authorized preventive treatment.",
        ]
        if req.observed_diseases:
            actions.insert(0, f"Prioritize scouting near previously flagged blocks ({', '.join(req.observed_diseases)}).")

        disclaimer = (
            "Environmental Suitability Estimate Only: This baseline index evaluates whether weather and microclimate "
            "conditions favor pathogen development. Environmental suitability does NOT prove that a pathogen is present "
            "and is NOT a scientifically validated multi-year epidemiological forecast."
        )

        if persist:
            db.add(
                RiskAssessment(
                    id=assessment_id,
                    farm_id=req.farm_id,
                    risk_score=total_score,
                    risk_level=risk_level,
                    temperature_c=req.temperature_c,
                    humidity_pct=req.humidity_pct,
                    rainfall_mm_72h=req.rainfall_mm_72h,
                    leaf_wetness_hours=req.leaf_wetness_hours,
                    soil_moisture_pct=req.soil_moisture_pct,
                    growth_stage=req.growth_stage,
                    primary_diseases_json=json.dumps(categories),
                    contributing_factors_json=json.dumps([f.model_dump() for f in factors]),
                    forecast_json=json.dumps([p.model_dump() for p in forecast]),
                    recommendations_json=json.dumps(actions),
                    model_mode=self.settings.risk_model_mode,
                    is_demo_mode=self.settings.risk_model_mode == "rule_based_baseline",
                    created_at=now,
                )
            )
            db.commit()

            if risk_level in ("High", "Very High"):
                self.notifier.create_alert(
                    db,
                    farm_id=req.farm_id,
                    title=f"High Environmental Risk ({risk_level}: {total_score:.0f}/100)",
                    description=(
                        f"Microclimate conditions (RH {req.humidity_pct:.1f}%, leaf wetness {req.leaf_wetness_hours:.1f}h, "
                        f"temp {req.temperature_c:.1f}°C) favor {categories[0]}. Environmental suitability only."
                    ),
                    category="High Environmental Risk",
                    severity="High" if risk_level == "High" else "Critical",
                    recommended_action=actions[0],
                    is_simulated=True,
                )

        return RiskAssessmentResponse(
            assessment_id=assessment_id,
            created_at=now,
            farm_id=req.farm_id,
            risk_score=total_score,
            risk_level=risk_level,
            disease_categories_at_risk=categories,
            contributing_factors=factors,
            short_term_forecast=forecast,
            recommended_monitoring_actions=actions,
            scientific_disclaimer=disclaimer,
            model_mode=self.settings.risk_model_mode,
            is_demo_mode=self.settings.risk_model_mode == "rule_based_baseline",
        )
