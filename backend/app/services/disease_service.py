"""Disease image analysis service with strict confidence vs severity separation."""

from __future__ import annotations

import json
import uuid
from typing import Optional

from sqlalchemy.orm import Session

from app.ai_models.inference_adapter import VisionInferenceAdapter
from app.config import get_settings
from app.models.db_models import DiseaseAnalysis, DiseasePrediction, OliveTree, PcbNode, utc_now
from app.schemas.api_schemas import AffectedRegion, ClassProbability, DiseaseAnalysisResponse, PlantPart
from app.services.notification_service import NotificationService


DISEASE_CATALOG: dict[str, dict] = {
    "peacock_spot": {
        "name": "Peacock Spot",
        "scientific_name": "Venturia oleagina",
        "description": (
            "Fungal foliar disease causing characteristic circular dark lesions often surrounded by a yellow halo "
            "on the upper surface of olive leaves."
        ),
        "symptoms": [
            "Circular dark green to brown-black spots on upper leaf surface",
            "Yellow chlorotic halo surrounding mature lesions",
            "Premature defoliation on lower shaded branches",
        ],
        "possible_causes": [
            "Fungal infection by Venturia oleagina conidia",
            "Rain-splash spread from latent lesions persisting in dense foliage",
        ],
        "environmental_factors": [
            "Mild temperatures (10–20°C)",
            "Relative humidity >= 80%",
            "Prolonged leaf wetness (> 8–12 hours)",
        ],
        "preventive_actions": [
            "Prune dense canopy interiors during dry weather to improve airflow and light penetration.",
            "Remove heavily fallen infected leaves where practical.",
            "Avoid excessive nitrogen fertilization promoting overly dense tender foliage.",
            "Consult a certified agronomist before selecting any approved protective program.",
        ],
    },
    "anthracnose": {
        "name": "Anthracnose",
        "scientific_name": "Colletotrichum spp.",
        "description": (
            "Fungal fruit and twig rot disease affecting ripening olives during warm, wet autumn weather, "
            "causing sunken lesions, fruit mummification, and degraded oil quality."
        ),
        "symptoms": [
            "Sunken dark brown necrotic lesions on olive fruits",
            "Gelatinous orange-pink spore masses under high humidity",
            "Shriveled mummified fruits remaining on branches or dropping early",
        ],
        "possible_causes": [
            "Infection by Colletotrichum spp. fungi during veraison and ripening",
            "Carryover inoculum from mummified fruits and infected twigs",
        ],
        "environmental_factors": [
            "Temperatures 18–26°C paired with rainfall",
            "Relative humidity > 85% in low-lying humid blocks",
        ],
        "preventive_actions": [
            "Prioritize early harvesting in susceptible cultivars or humid parcels.",
            "Prune canopies to accelerate fruit drying after rain events.",
            "Remove mummified fruits after harvest to reduce inoculum.",
            "Consult a regional agricultural advisor for pre-harvest protection guidance.",
        ],
    },
    "cercosporiosis": {
        "name": "Cercosporiosis",
        "scientific_name": "Pseudocercospora cladosporioides",
        "description": (
            "Fungal leaf mold ('lead disease') producing diffuse yellowing on the upper leaf blade and a dusty "
            "grayish-sooty fungal layer on the underside of mature olive leaves."
        ),
        "symptoms": [
            "Diffuse chlorotic patches on the upper leaf surface",
            "Grayish to dark sooty-velvety sporulation on the lower leaf surface",
            "Progressive defoliation weakening fruiting shoots",
        ],
        "possible_causes": [
            "Fungal infection by Pseudocercospora cladosporioides",
            "Persistent canopy humidity in poorly ventilated orchards",
        ],
        "environmental_factors": [
            "Prolonged high humidity and mild temperatures (15–22°C)",
            "Dense unpruned canopies restricting airflow",
        ],
        "preventive_actions": [
            "Improve orchard ventilation through selective structural pruning.",
            "Monitor shaded lower foliage closely after prolonged humid periods.",
            "Avoid evening irrigation that prolongs canopy wetness.",
        ],
    },
    "olive_knot": {
        "name": "Olive Knot",
        "scientific_name": "Pseudomonas savastanoi pv. oleae",
        "description": (
            "Bacterial disease forming rough woody galls on twigs and branches after bacteria enter through "
            "pruning cuts, frost cracks, hail damage, or harvest wounds."
        ),
        "symptoms": [
            "Rough irregular woody galls or tumors on twigs and branches",
            "Reduced shoot vigor and localized dieback distal to dense galls",
            "Galls clustered around pruning cuts or hail/frost wounds",
        ],
        "possible_causes": [
            "Bacterial entry by Pseudomonas savastanoi pv. oleae via bark wounds or leaf scars",
            "Rain-splash dispersal and contaminated pruning tools",
        ],
        "environmental_factors": [
            "Rainy weather coinciding with fresh pruning, frost, or hail wounds",
        ],
        "preventive_actions": [
            "Prune ONLY during dry weather forecasts.",
            "Disinfect pruning shears and saws between trees.",
            "Remove heavily galled shoots in dry weather and destroy prunings.",
            "Avoid mechanical bark bruising during harvest.",
        ],
    },
    "black_scale": {
        "name": "Black Scale",
        "scientific_name": "Saissetia oleae",
        "description": (
            "Sap-sucking scale insect that settles on young twigs and the underside of leaves. Its honeydew "
            "covers the foliage and feeds sooty mould, which blocks light and weakens the tree."
        ),
        "symptoms": [
            "Brown to black domed scales (2–5 mm) with an 'H' ridge on twigs and leaf undersides",
            "Sticky honeydew on leaves and fruits",
            "Black sooty mould layer, ants attracted to the canopy",
        ],
        "possible_causes": [
            "Infestation by Saissetia oleae, favoured by dense humid canopies",
            "Excessive nitrogen fertilisation producing tender growth",
        ],
        "environmental_factors": [
            "Mild humid summers and dense, unpruned canopies",
            "Low activity of natural enemies (e.g. Metaphycus parasitoids)",
        ],
        "preventive_actions": [
            "Open the canopy by pruning to expose scales to summer heat.",
            "Limit nitrogen fertilisation and control ants that protect the scales.",
            "Protect natural enemies; avoid broad-spectrum insecticides.",
            "Consult an agricultural advisor about approved treatments at the crawler stage.",
        ],
    },
    "olive_psyllid": {
        "name": "Olive Psyllid",
        "scientific_name": "Euphyllura olivina",
        "description": (
            "Small sap-sucking insect whose nymphs produce white cottony wax on flower clusters and young shoots "
            "in spring, which can cause flower and fruit drop."
        ),
        "symptoms": [
            "White cottony wax masses on inflorescences and shoot tips",
            "Honeydew and sooty mould on young growth",
            "Flower and young fruit drop during heavy infestations",
        ],
        "possible_causes": [
            "Infestation by Euphyllura olivina, peaking in spring",
            "Dense, vigorous canopies with many tender shoots",
        ],
        "environmental_factors": [
            "Mild spring temperatures (about 20–25°C) with moderate humidity",
            "Populations drop in hot dry summer weather",
        ],
        "preventive_actions": [
            "Scout flower clusters weekly in spring for white wax.",
            "Prune to aerate the canopy and avoid excess nitrogen.",
            "Protect natural enemies (lacewings, ladybirds).",
            "Consult an agricultural advisor before any treatment during flowering.",
        ],
    },
    "healthy_leaf": {
        "name": "Healthy Leaf",
        "scientific_name": "Olea europaea",
        "description": (
            "No characteristic visual lesions or necrotic patterns detected on the submitted sample. "
            "Tissue color and margins appear consistent with healthy olive foliage."
        ),
        "symptoms": [
            "Uniform olive-green epidermis without necrotic halos or galls",
            "Intact leaf margins and normal surface texture",
        ],
        "possible_causes": ["Healthy physiological status (no visible disease pattern detected)."],
        "environmental_factors": ["Continue tracking weather favorability and soil moisture."],
        "preventive_actions": [
            "Continue routine weekly visual scouting across representative orchard blocks.",
            "Monitor Disease Risk Prediction alerts after rainfall or high-humidity nights.",
            "Maintain balanced drip irrigation and annual aeration pruning.",
        ],
    },
    "other_unknown": {
        "name": "Other / Unknown",
        "scientific_name": "Unclassified or Uncertain Sample",
        "description": (
            "The submitted image does not match supported disease classes with sufficient clarity or falls "
            "outside the model's supported training domain (e.g., blurry photo, non-olive subject, or abiotic injury)."
        ),
        "symptoms": [
            "Unclear visual features or unsupported symptom pattern",
        ],
        "possible_causes": [
            "Image blur, poor lighting, distant framing, or abiotic/pest condition outside the vision model classes",
        ],
        "environmental_factors": [
            "Check IoT environmental sensors and recent weather for abiotic stress clues (frost, heat, drought).",
        ],
        "preventive_actions": [
            "Retake a well-lit, sharp close-up photo of a single affected leaf, fruit, or branch.",
            "Consult an agricultural specialist or plant pathology laboratory if field symptoms persist.",
        ],
    },
}


class DiseaseService:
    """Runs disease inference, persists analysis & predictions, and emits alerts."""

    def __init__(self) -> None:
        self.settings = get_settings()
        self.adapter = VisionInferenceAdapter(
            inference_mode=self.settings.inference_mode,
            model_version=self.settings.model_version,
            weights_path=self.settings.model_weights_path,
            uncertainty_threshold=self.settings.confidence_uncertainty_threshold,
            class_map=self.settings.model_class_map,
        )
        self.notifier = NotificationService()

    @staticmethod
    def _environment(db: Session, farm_id: str, tree_id: Optional[str]) -> dict[str, str]:
        """Conditions at scan time: weather API + the soil node linked to the scanned tree."""
        from app.services.node_service import NodeService

        env: dict[str, str] = {}
        weather, _ = NodeService.weather_summary(db, farm_id)
        if weather:
            env["Air temp"] = f"{weather.temperature_c:.1f}°C"
            env["Humidity"] = f"{weather.humidity_pct:.0f}%"
            env["Rain next 24h"] = f"{weather.rain_next_24h_mm:.1f} mm"
            env["Weather risk"] = weather.risk_level
        if tree_id:
            for node in db.query(PcbNode).filter(PcbNode.farm_id == farm_id).all():
                if tree_id in json.loads(node.tree_ids_json or "[]"):
                    r = NodeService._latest(db, node.id)
                    if r:
                        env["Soil moisture"] = f"{r.soil_moisture_pct:.0f}% ({node.node_code})"
                        if r.soil_temperature_c is not None:
                            env["Soil temp"] = f"{r.soil_temperature_c:.1f}°C"
                    break
        return env

    def analyze_image(
        self,
        db: Session,
        *,
        image_bytes: bytes,
        filename: str,
        farm_id: str,
        plant_part: PlantPart = "leaf",
        tree_id: Optional[str] = None,
        user_id: Optional[str] = None,
        latitude: Optional[float] = None,
        longitude: Optional[float] = None,
        farmer_observations: str = "",
        demo_sample_key: Optional[str] = None,
    ) -> DiseaseAnalysisResponse:
        raw = self.adapter.predict(
            image_bytes=image_bytes,
            filename=filename,
            plant_part=plant_part,
            demo_sample_key=demo_sample_key,
        )
        info = DISEASE_CATALOG[raw.disease_key]
        now = utc_now()
        analysis_id = f"scan-{uuid.uuid4().hex[:8]}"

        env_snapshot = self._environment(db, farm_id, tree_id)

        tree_code: Optional[str] = None
        if tree_id:
            tree = db.query(OliveTree).filter(OliveTree.id == tree_id).first()
            if tree:
                tree_code = tree.tree_code
                if latitude is None:
                    latitude = tree.latitude
                if longitude is None:
                    longitude = tree.longitude
                tree.last_inspection_at = now
                if raw.disease_key == "healthy_leaf":
                    tree.health_status = "Healthy"
                    tree.latest_diagnosis = "Healthy Leaf"
                elif raw.is_unknown_class or raw.is_uncertain:
                    tree.health_status = "Needs Inspection"
                    tree.latest_diagnosis = "Uncertain scan - manual inspection needed"
                else:
                    tree.health_status = "Suspected Disease"
                    tree.latest_diagnosis = f"{info['name']} - Possible ({'Demo' if raw.is_demo_mode else 'AI'})"

        confidence_note = (
            "Model confidence indicates classification certainty only — NOT the percentage of the tree affected. "
            "Severity is reported as 'Not estimated' because no validated lesion quantification method is active."
        )
        if raw.is_demo_mode:
            confidence_note = f"[DEMO MODE] {confidence_note}"

        uncertainty_warning: Optional[str] = None
        if raw.is_unknown_class:
            uncertainty_warning = (
                "Unknown or unsupported image: sample could not be reliably matched to supported olive disease classes. "
                "Please retake a clear close-up photo or consult a specialist."
            )
        elif raw.is_uncertain:
            uncertainty_warning = (
                "Low image clarity or moderate model uncertainty detected. Treat this output as preliminary and verify on-site."
            )

        record = DiseaseAnalysis(
            id=analysis_id,
            farm_id=farm_id,
            tree_id=tree_id,
            user_id=user_id,
            plant_part=plant_part,
            image_filename=filename,
            latitude=latitude,
            longitude=longitude,
            farmer_observations=farmer_observations,
            predicted_class=info["name"],
            scientific_name=info["scientific_name"],
            confidence_percent=raw.confidence_percent,
            estimated_severity=raw.estimated_severity,
            is_uncertain=raw.is_uncertain,
            is_unknown_class=raw.is_unknown_class,
            affected_regions_json=json.dumps(raw.affected_regions),
            recommendations_json=json.dumps(info["preventive_actions"]),
            env_snapshot_json=json.dumps(env_snapshot),
            model_version=raw.model_version,
            inference_mode=raw.inference_mode,
            is_demo_mode=raw.is_demo_mode,
            created_at=now,
        )
        db.add(record)
        for p in raw.top_predictions:
            db.add(
                DiseasePrediction(
                    id=f"pred-{uuid.uuid4().hex[:8]}",
                    analysis_id=analysis_id,
                    class_label=p["class_label"],
                    probability_percent=p["probability_percent"],
                    rank=p["rank"],
                )
            )
        db.commit()

        if raw.disease_key not in ("healthy_leaf", "other_unknown"):
            self.notifier.create_alert(
                db,
                farm_id=farm_id,
                tree_id=tree_id,
                title=f"Suspected Disease Detected: {info['name']}" + (f" ({tree_code})" if tree_code else ""),
                description=(
                    f"{'[Demo Mode] ' if raw.is_demo_mode else ''}Image analysis predicted {info['name']} "
                    f"({raw.confidence_percent:.1f}% model confidence; severity: {raw.estimated_severity})."
                ),
                category="Suspected Disease Detected",
                severity="High" if raw.confidence_percent >= 80 else "Warning",
                latitude=latitude,
                longitude=longitude,
                recommended_action=info["preventive_actions"][0],
                is_simulated=raw.is_demo_mode,
            )

        return DiseaseAnalysisResponse(
            analysis_id=analysis_id,
            created_at=now,
            farm_id=farm_id,
            tree_id=tree_id,
            tree_code=tree_code,
            plant_part=plant_part,
            latitude=latitude,
            longitude=longitude,
            farmer_observations=farmer_observations,
            predicted_disease=info["name"],
            scientific_name=info["scientific_name"],
            confidence_percent=raw.confidence_percent,
            estimated_severity=raw.estimated_severity,
            confidence_note=confidence_note,
            uncertainty_warning=uncertainty_warning,
            is_uncertain=raw.is_uncertain,
            is_unknown_class=raw.is_unknown_class,
            description=info["description"],
            symptoms=info["symptoms"],
            possible_causes=info["possible_causes"],
            environmental_factors=info["environmental_factors"],
            preventive_actions=info["preventive_actions"],
            affected_regions=[AffectedRegion(**r) for r in raw.affected_regions],
            top_predictions=[ClassProbability(**p) for p in raw.top_predictions],
            explainability_available=raw.explainability_available,
            model_version=raw.model_version,
            inference_mode=raw.inference_mode,
            is_demo_mode=raw.is_demo_mode,
            demo_sample_key=demo_sample_key or raw.disease_key,
            image_metadata=raw.image_metadata,
        )
