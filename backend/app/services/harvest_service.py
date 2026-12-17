"""Harvest records and the season yield report.

At harvest the farmer enters, per tree, the olives (kg) and the oil (litres) it gave. The report groups
trees by the soil node placed between them, ranks the zones by oil per tree, and explains why the weaker
zones gave less, by comparing what each zone lived through during the season (soil moisture, salinity,
heat, humid fungal days, disease scans) with the best zone.
"""

from __future__ import annotations

import json
import logging
import uuid
from collections import defaultdict
from datetime import datetime, timezone
from typing import Literal, Optional

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.db_models import DiseaseAnalysis, Farm, HarvestRecord, OliveTree, PcbNode, PcbReading, utc_now
from app.schemas.api_schemas import (
    HarvestRecordOut,
    HarvestReport,
    HarvestSaveRequest,
    ReportReason,
    PlanItem,
    SeasonConditions,
    TreePlan,
    TreeYield,
    ZoneReport,
)

logger = logging.getLogger(__name__)
Lang = Literal["fr", "ar", "en"]
NO_NODE = "—"

# Reason texts per language: {v} = this zone, {b} = best zone.
REASONS: dict[str, dict[str, str]] = {
    "dry_soil": {
        "fr": "Sol trop sec : {v} % des jours sous 20 % d'humidité (meilleure zone : {b} %). Le manque d'eau réduit la taille des olives et l'huile.",
        "ar": "تربة جافة جدًا: {v} % من الأيام تحت 20 % رطوبة (أفضل منطقة: {b} %). نقص الماء يصغّر حجم الزيتون ويقلل الزيت.",
        "en": "Soil too dry: {v} % of days below 20 % moisture (best zone: {b} %). Water shortage gives smaller olives and less oil.",
    },
    "wet_soil": {
        "fr": "Sol trop humide : {v} % des jours au-dessus de 85 % (meilleure zone : {b} %). Racines asphyxiées et maladies favorisées.",
        "ar": "تربة مشبعة بالماء: {v} % من الأيام فوق 85 % (أفضل منطقة: {b} %). اختناق الجذور وانتشار الأمراض.",
        "en": "Soil too wet: {v} % of days above 85 % (best zone: {b} %). Roots lack air and diseases spread.",
    },
    "salinity": {
        "fr": "Sol salé : EC moyenne {v} dS/m (meilleure zone : {b} dS/m). Au-delà de 4 dS/m, l'olivier produit moins.",
        "ar": "تربة مالحة: متوسط الملوحة {v} dS/m (أفضل منطقة: {b} dS/m). فوق 4 dS/m ينقص إنتاج الزيتون.",
        "en": "Salty soil: average EC {v} dS/m (best zone: {b} dS/m). Above 4 dS/m olive yield drops.",
    },
    "heat": {
        "fr": "Plus de chaleur : {v} jours très chauds (meilleure zone : {b}). La chaleur pendant la floraison et la nouaison fait chuter les fruits.",
        "ar": "حرارة أكثر: {v} يوم حار جدًا (أفضل منطقة: {b}). الحرارة أثناء الإزهار والعقد تسبب تساقط الثمار.",
        "en": "More heat: {v} very hot days (best zone: {b}). Heat during flowering and fruit set makes fruit drop.",
    },
    "fungal": {
        "fr": "Air humide : {v} jours à plus de 85 % d'humidité (meilleure zone : {b}). Conditions de l'œil de paon et de l'anthracnose.",
        "ar": "هواء رطب: {v} يوم فوق 85 % رطوبة (أفضل منطقة: {b}). ظروف مناسبة لعين الطاووس والأنثراكنوز.",
        "en": "Humid air: {v} days above 85 % humidity (best zone: {b}). Peacock spot and anthracnose conditions.",
    },
    "disease": {
        "fr": "Maladies ou ravageurs détectés au scan : {v} (meilleure zone : {b}).",
        "ar": "أمراض أو آفات اكتُشفت بالفحص: {v} (أفضل منطقة: {b}).",
        "en": "Diseases or pests found by scans: {v} (best zone: {b}).",
    },
    "low_oil_content": {
        "fr": "Moins d'huile par kilo : {v} L/100 kg (meilleure zone : {b}). Souvent lié au stress hydrique pendant la lipogenèse, aux maladies du fruit ou à une récolte tardive.",
        "ar": "زيت أقل في كل كيلو: {v} لتر/100 كغ (أفضل منطقة: {b}). غالبًا بسبب العطش أثناء تكوّن الزيت أو أمراض الثمار أو الجني المتأخر.",
        "en": "Less oil per kilo: {v} L/100 kg (best zone: {b}). Often due to water stress while oil builds up, fruit diseases or late harvest.",
    },
    "no_data": {
        "fr": "Pas de capteur sur ces arbres : impossible d'expliquer avec des mesures.",
        "ar": "لا يوجد مستشعر عند هذه الأشجار: لا يمكن التفسير بالقياسات.",
        "en": "No sensor on these trees: cannot be explained with measurements.",
    },
    "no_clear_reason": {
        "fr": "Pas de cause claire dans les mesures : vérifiez la taille, l'alternance (année « creuse »), l'âge des arbres et la pollinisation.",
        "ar": "لا يوجد سبب واضح في القياسات: تحقق من التقليم وظاهرة المعاومة وعمر الأشجار والتلقيح.",
        "en": "No clear cause in the measurements: check pruning, alternate bearing (off year), tree age and pollination.",
    },
}

# What a weaker tree lacks ({cur} = this tree, {tgt} = the best trees) and what to do so it catches up.
PLAN: dict[str, dict[str, dict[str, str]]] = {
    "water": {
        "lack": {"fr": "Manque d'eau : humidité du sol {cur} % (meilleurs arbres : {tgt} %).",
                 "ar": "نقص الماء: رطوبة التربة {cur} % (أفضل الأشجار: {tgt} %).",
                 "en": "Not enough water: soil moisture {cur} % (best trees: {tgt} %)."},
        "act": {"fr": "Irriguez plus souvent ou plus longtemps pour garder le sol autour de {tgt} % (voir le capteur), surtout de la floraison à la formation de l'huile (avril → octobre). Paillez au pied pour garder l'humidité.",
                "ar": "زد في عدد مرات الري أو مدته لتبقى رطوبة التربة حوالي {tgt} % (حسب المستشعر)، خاصة من الإزهار إلى تكوّن الزيت (أفريل ← أكتوبر). غطِّ التربة عند الجذع للحفاظ على الرطوبة.",
                "en": "Irrigate more often or longer to keep the soil around {tgt} % (check the sensor), especially from flowering to oil build-up (April → October). Mulch around the trunk to keep moisture."},
    },
    "drainage": {
        "lack": {"fr": "Trop d'eau : sol détrempé {cur} % des jours (meilleurs arbres : {tgt} %).",
                 "ar": "ماء زائد: التربة مشبعة {cur} % من الأيام (أفضل الأشجار: {tgt} %).",
                 "en": "Too much water: soil waterlogged {cur} % of days (best trees: {tgt} %)."},
        "act": {"fr": "Réduisez l'irrigation ici et améliorez le drainage (rigole, butte) : les racines doivent respirer.",
                "ar": "قلّل الري هنا وحسّن الصرف (ساقية أو تعلية التربة): الجذور تحتاج للهواء.",
                "en": "Reduce irrigation here and improve drainage (ditch, raised bed): roots need air."},
    },
    "salinity": {
        "lack": {"fr": "Sol plus salé : EC {cur} dS/m (meilleurs arbres : {tgt} dS/m).",
                 "ar": "تربة أكثر ملوحة: EC {cur} dS/m (أفضل الأشجار: {tgt} dS/m).",
                 "en": "Saltier soil: EC {cur} dS/m (best trees: {tgt} dS/m)."},
        "act": {"fr": "Faites un lessivage (irrigation abondante avec l'eau la moins salée), apportez du gypse et de la matière organique, évitez les engrais salins ; objectif EC sous {tgt} dS/m.",
                "ar": "اغسل التربة (ري غزير بأقل ماء ملوحة)، أضف الجبس والمادة العضوية، وتجنب الأسمدة المالحة؛ الهدف EC أقل من {tgt} dS/m.",
                "en": "Leach the soil (heavy irrigation with the least salty water), add gypsum and organic matter, avoid salty fertilisers; aim for EC below {tgt} dS/m."},
    },
    "fungal": {
        "lack": {"fr": "Air plus humide : {cur} jours humides (meilleurs arbres : {tgt}).",
                 "ar": "هواء أكثر رطوبة: {cur} يوم رطب (أفضل الأشجار: {tgt}).",
                 "en": "More humid air: {cur} humid days (best trees: {tgt})."},
        "act": {"fr": "Taillez pour aérer le centre de l'arbre, scannez les feuilles après les pluies et demandez à un conseiller une protection préventive (œil de paon, anthracnose).",
                "ar": "قلّم لتهوية وسط الشجرة، افحص الأوراق بعد الأمطار، واستشر مرشدًا فلاحيًا حول الوقاية (عين الطاووس، الأنثراكنوز).",
                "en": "Prune to open the centre of the tree, scan leaves after rain and ask an advisor about preventive protection (peacock spot, anthracnose)."},
    },
    "disease": {
        "lack": {"fr": "Maladies ou ravageurs détectés : {cur} scans (meilleurs arbres : {tgt}).",
                 "ar": "أمراض أو آفات مكتشفة: {cur} فحص (أفضل الأشجار: {tgt}).",
                 "en": "Diseases or pests found: {cur} scans (best trees: {tgt})."},
        "act": {"fr": "Traitez selon le résultat du scan (voir l'assistant), coupez et brûlez le bois atteint, désinfectez les outils de taille.",
                "ar": "عالج حسب نتيجة الفحص (اسأل المساعد)، اقطع الخشب المصاب واحرقه، وعقّم أدوات التقليم.",
                "en": "Treat according to the scan result (ask the assistant), cut and burn infected wood, disinfect pruning tools."},
    },
    "harvest_timing": {
        "lack": {"fr": "Moins d'huile par kilo : {cur} L/100 kg (meilleurs arbres : {tgt}).",
                 "ar": "زيت أقل في كل كيلو: {cur} لتر/100 كغ (أفضل الأشجار: {tgt}).",
                 "en": "Less oil per kilo: {cur} L/100 kg (best trees: {tgt})."},
        "act": {"fr": "Récoltez à bonne maturité (olives tournantes, violettes), pressez dans les 24 h et évitez le manque d'eau en août–septembre, quand l'huile se forme.",
                "ar": "اجنِ في وقت النضج المناسب (عندما يتلوّن الزيتون إلى البنفسجي)، اعصر خلال 24 ساعة، وتجنب العطش في أوت–سبتمبر عند تكوّن الزيت.",
                "en": "Harvest at the right ripeness (olives turning purple), press within 24 h and avoid water stress in August–September, when the oil forms."},
    },
    "no_sensor": {
        "lack": {"fr": "Pas de capteur : la cause ne peut pas être mesurée.",
                 "ar": "لا يوجد مستشعر: لا يمكن قياس السبب.",
                 "en": "No sensor: the cause cannot be measured."},
        "act": {"fr": "Installez un capteur PCB entre ces arbres pour suivre le sol et l'air la saison prochaine.",
                "ar": "ركّب مستشعر PCB بين هذه الأشجار لمتابعة التربة والهواء في الموسم القادم.",
                "en": "Install a PCB sensor between these trees to follow soil and air next season."},
    },
    "other": {
        "lack": {"fr": "Les mesures du sol et de l'air sont proches des meilleurs arbres.",
                 "ar": "قياسات التربة والهواء قريبة من أفضل الأشجار.",
                 "en": "Soil and air measurements are close to the best trees."},
        "act": {"fr": "Vérifiez la taille, l'alternance (année creuse), la fertilisation (analyse de sol N-P-K) et l'âge de l'arbre.",
                "ar": "تحقق من التقليم، المعاومة (سنة ضعيفة)، التسميد (تحليل التربة N-P-K) وعمر الشجرة.",
                "en": "Check pruning, alternate bearing (off year), fertilisation (soil test N-P-K) and the tree's age."},
    },
}

T: dict[str, dict[str, str]] = {
    "title": {"fr": "Rapport de récolte", "ar": "تقرير الجني", "en": "Harvest report"},
    "season": {"fr": "Saison", "ar": "الموسم", "en": "Season"},
    "totals": {"fr": "Totaux", "ar": "المجاميع", "en": "Totals"},
    "trees": {"fr": "Arbres récoltés", "ar": "الأشجار المجنية", "en": "Trees harvested"},
    "olives": {"fr": "Olives", "ar": "الزيتون", "en": "Olives"},
    "oil": {"fr": "Huile", "ar": "الزيت", "en": "Oil"},
    "yield": {"fr": "Rendement en huile", "ar": "مردود الزيت", "en": "Oil yield"},
    "zones": {"fr": "Classement des zones (1 capteur = 4 arbres)", "ar": "ترتيب المناطق (مستشعر = 4 أشجار)", "en": "Zone ranking (1 sensor = 4 trees)"},
    "zone": {"fr": "Zone", "ar": "المنطقة", "en": "Zone"},
    "perTree": {"fr": "Huile / arbre", "ar": "زيت / شجرة", "en": "Oil / tree"},
    "vsBest": {"fr": "vs meilleure", "ar": "مقارنة بالأفضل", "en": "vs best"},
    "why": {"fr": "Pourquoi ces zones ont donné moins", "ar": "لماذا أعطت هذه المناطق أقل", "en": "Why these zones gave less"},
    "treesTable": {"fr": "Détail par arbre", "ar": "التفاصيل لكل شجرة", "en": "Per tree"},
    "tree": {"fr": "Arbre", "ar": "الشجرة", "en": "Tree"},
    "summary": {"fr": "Résumé de l'assistant", "ar": "ملخص المساعد", "en": "Assistant summary"},
    "demo": {"fr": "⚠️ Données de démonstration (simulées).", "ar": "⚠️ بيانات تجريبية (محاكاة).", "en": "⚠️ Demo data (simulated)."},
    "best": {"fr": "Meilleure zone", "ar": "أفضل منطقة", "en": "Best zone"},
    "noSensor": {"fr": "sans capteur", "ar": "بدون مستشعر", "en": "no sensor"},
    "plan": {"fr": "Plan pour égaliser les arbres", "ar": "خطة لتسوية إنتاج الأشجار", "en": "Plan to bring every tree to the same level"},
    "planIntro": {"fr": "Uniformité : {u} %. Objectif : {tgt} L d'huile par arbre (niveau des meilleurs arbres). Gain possible : +{g} L.",
                  "ar": "التجانس: {u} %. الهدف: {tgt} لتر زيت لكل شجرة (مستوى أفضل الأشجار). الربح الممكن: +{g} لتر.",
                  "en": "Uniformity: {u} %. Target: {tgt} L of oil per tree (level of the best trees). Possible gain: +{g} L."},
}


def _aware(dt: datetime) -> datetime:
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def _r(v: Optional[float], d: int = 1) -> Optional[float]:
    return None if v is None else round(v, d)


class HarvestService:
    # ------------------------------------------------------------------ records
    @staticmethod
    def _out(r: HarvestRecord, code: str) -> HarvestRecordOut:
        return HarvestRecordOut(
            id=r.id,
            tree_id=r.tree_id,
            tree_code=code,
            season=r.season,
            harvest_date=_aware(r.harvest_date),
            olives_kg=r.olives_kg,
            oil_liters=r.oil_liters,
            oil_yield_pct=round(r.oil_liters / r.olives_kg * 100, 1) if r.olives_kg else None,
            notes=r.notes,
            is_simulated=r.is_simulated,
        )

    def list(self, db: Session, farm_id: str, season: int) -> list[HarvestRecordOut]:
        codes = {t.id: t.tree_code for t in db.query(OliveTree).filter(OliveTree.farm_id == farm_id)}
        rows = db.query(HarvestRecord).filter(HarvestRecord.farm_id == farm_id, HarvestRecord.season == season).all()
        return sorted((self._out(r, codes.get(r.tree_id, r.tree_id)) for r in rows), key=lambda o: o.tree_code)

    @staticmethod
    def seasons(db: Session, farm_id: str) -> list[int]:
        rows = db.query(HarvestRecord.season).filter(HarvestRecord.farm_id == farm_id).distinct().all()
        return sorted({r[0] for r in rows}, reverse=True)

    def save(self, db: Session, req: HarvestSaveRequest) -> list[HarvestRecordOut]:
        """Create or replace one record per tree and season (entering a tree again updates it)."""
        trees = {t.id: t for t in db.query(OliveTree).filter(OliveTree.farm_id == req.farm_id)}
        when = req.harvest_date or utc_now()
        for e in req.entries:
            if e.tree_id not in trees:
                raise HTTPException(status_code=404, detail=f"Tree {e.tree_id} is not in this farm.")
            if e.oil_liters > e.olives_kg:
                raise HTTPException(status_code=422, detail=f"{trees[e.tree_id].tree_code}: more litres of oil than kg of olives.")
            row = (
                db.query(HarvestRecord)
                .filter(HarvestRecord.tree_id == e.tree_id, HarvestRecord.season == req.season)
                .first()
            )
            if row is None:
                row = HarvestRecord(id=f"harvest-{uuid.uuid4().hex[:8]}", farm_id=req.farm_id, tree_id=e.tree_id, season=req.season)
                db.add(row)
            row.harvest_date = when
            row.olives_kg = e.olives_kg
            row.oil_liters = e.oil_liters
            row.notes = e.notes.strip()
            row.is_simulated = False
        db.commit()
        return self.list(db, req.farm_id, req.season)

    @staticmethod
    def delete(db: Session, record_id: str) -> None:
        row = db.query(HarvestRecord).filter(HarvestRecord.id == record_id).first()
        if row is None:
            raise HTTPException(status_code=404, detail="Harvest record not found.")
        db.delete(row)
        db.commit()

    # ------------------------------------------------------------------ season conditions
    @staticmethod
    def conditions(readings: list[PcbReading]) -> SeasonConditions:
        if not readings:
            return SeasonConditions(readings=0)
        by_day: dict[str, list[PcbReading]] = defaultdict(list)
        for r in readings:
            by_day[_aware(r.recorded_at).strftime("%Y-%m-%d")].append(r)
        n_days = len(by_day)

        def avg(vals: list[Optional[float]]) -> Optional[float]:
            v = [x for x in vals if x is not None]
            return sum(v) / len(v) if v else None

        day_moist = [avg([r.soil_moisture_pct for r in rs]) for rs in by_day.values()]
        dry = sum(1 for m in day_moist if m is not None and m < 20)
        wet = sum(1 for m in day_moist if m is not None and m > 85)
        hot = sum(
            1
            for rs in by_day.values()
            if any((r.air_temperature_c or -99) >= 38 or (r.soil_temperature_c or -99) >= 32 for r in rs)
        )
        humid = sum(1 for rs in by_day.values() if (avg([r.air_humidity_pct for r in rs]) or 0) >= 85)
        return SeasonConditions(
            readings=len(readings),
            soil_moisture_avg=_r(avg([r.soil_moisture_pct for r in readings])),
            dry_days_pct=round(dry / n_days * 100, 1),
            wet_days_pct=round(wet / n_days * 100, 1),
            ec25_avg=_r(avg([r.ec25_ms_cm for r in readings]), 2),
            soil_temp_avg=_r(avg([r.soil_temperature_c for r in readings])),
            hot_days=hot,
            humid_days=humid,
            air_temp_avg=_r(avg([r.air_temperature_c for r in readings])),
            air_humidity_avg=_r(avg([r.air_humidity_pct for r in readings])),
        )

    @staticmethod
    def explain(zone: ZoneReport, best: ZoneReport, lang: Lang) -> list[ReportReason]:
        """Compare a weaker zone with the best one, parameter by parameter."""

        def reason(code: str, v: Optional[float], b: Optional[float]) -> ReportReason:
            fmt = lambda x: "—" if x is None else (f"{x:.0f}" if abs(x) >= 10 or float(x).is_integer() else f"{x:.1f}")  # noqa: E731
            return ReportReason(code=code, value=v, best_value=b, message=REASONS[code][lang].format(v=fmt(v), b=fmt(b)))

        if zone.node_code == NO_NODE or zone.conditions.readings == 0:
            out = [reason("no_data", None, None)]
        else:
            c, bc = zone.conditions, best.conditions
            out = []
            if (c.dry_days_pct or 0) > (bc.dry_days_pct or 0) + 10:
                out.append(reason("dry_soil", c.dry_days_pct, bc.dry_days_pct))
            if (c.wet_days_pct or 0) > (bc.wet_days_pct or 0) + 10:
                out.append(reason("wet_soil", c.wet_days_pct, bc.wet_days_pct))
            if c.ec25_avg is not None and (c.ec25_avg >= 4.0 or c.ec25_avg > (bc.ec25_avg or 0) + 1.0):
                out.append(reason("salinity", c.ec25_avg, bc.ec25_avg))
            if (c.hot_days or 0) > (bc.hot_days or 0) + 5:
                out.append(reason("heat", c.hot_days, bc.hot_days))
            if (c.humid_days or 0) > (bc.humid_days or 0) + 15:
                out.append(reason("fungal", c.humid_days, bc.humid_days))
        if zone.disease_scans > best.disease_scans:
            out.append(reason("disease", zone.disease_scans, best.disease_scans))
        if zone.oil_yield_pct is not None and best.oil_yield_pct is not None and zone.oil_yield_pct < best.oil_yield_pct - 1.5:
            out.append(reason("low_oil_content", zone.oil_yield_pct, best.oil_yield_pct))
        if not out:
            out.append(reason("no_clear_reason", None, None))
        return out

    # ------------------------------------------------------------------ report
    def build(self, db: Session, farm_id: str, season: int, lang: Lang) -> HarvestReport:
        farm = db.query(Farm).filter(Farm.id == farm_id).first()
        if farm is None:
            raise HTTPException(status_code=404, detail="Farm not found.")
        records = db.query(HarvestRecord).filter(HarvestRecord.farm_id == farm_id, HarvestRecord.season == season).all()
        if not records:
            raise HTTPException(status_code=404, detail=f"No harvest entered for {season}.")
        trees = {t.id: t for t in db.query(OliveTree).filter(OliveTree.farm_id == farm_id)}
        nodes = db.query(PcbNode).filter(PcbNode.farm_id == farm_id).all()
        node_of: dict[str, PcbNode] = {}
        for n in nodes:
            for tid in json.loads(n.tree_ids_json or "[]"):
                node_of[tid] = n

        start = datetime(season, 1, 1, tzinfo=timezone.utc)
        end = max(_aware(r.harvest_date) for r in records)
        groups: dict[str, list[HarvestRecord]] = defaultdict(list)
        for r in records:
            n = node_of.get(r.tree_id)
            groups[n.id if n else NO_NODE].append(r)

        zones: list[ZoneReport] = []
        for key, recs in groups.items():
            node = next((n for n in nodes if n.id == key), None)
            readings = (
                db.query(PcbReading)
                .filter(PcbReading.node_id == node.id, PcbReading.recorded_at >= start, PcbReading.recorded_at <= end)
                .all()
                if node
                else []
            )
            tree_ids = [r.tree_id for r in recs]
            scans = (
                db.query(DiseaseAnalysis)
                .filter(
                    DiseaseAnalysis.tree_id.in_(tree_ids),
                    DiseaseAnalysis.created_at >= start,
                    DiseaseAnalysis.created_at <= end,
                    DiseaseAnalysis.predicted_class.notin_(["Healthy Leaf", "Other / Unknown"]),
                )
                .count()
            )
            olives = sum(r.olives_kg for r in recs)
            oil = sum(r.oil_liters for r in recs)
            zones.append(
                ZoneReport(
                    node_id=node.id if node else None,
                    node_code=node.node_code if node else NO_NODE,
                    tree_codes=sorted(trees[t].tree_code for t in tree_ids if t in trees),
                    trees_harvested=len(recs),
                    olives_kg=round(olives, 1),
                    oil_liters=round(oil, 1),
                    oil_per_tree_l=round(oil / len(recs), 2),
                    oil_yield_pct=round(oil / olives * 100, 1) if olives else None,
                    rank=0,
                    vs_best_pct=0,
                    conditions=self.conditions(readings),
                    disease_scans=scans,
                    reasons=[],
                )
            )

        zones.sort(key=lambda z: z.oil_per_tree_l, reverse=True)
        sensor_zones = [z for z in zones if z.node_code != NO_NODE]
        best = sensor_zones[0] if sensor_zones else zones[0]
        for i, z in enumerate(zones, 1):
            z.rank = i
            z.vs_best_pct = round(z.oil_per_tree_l / best.oil_per_tree_l * 100, 0) if best.oil_per_tree_l else 0
            if z is not best and z.vs_best_pct < 95:
                z.reasons = self.explain(z, best, lang)

        tree_rows = sorted(records, key=lambda r: r.oil_liters, reverse=True)
        tree_yields = [
            TreeYield(
                tree_id=r.tree_id,
                tree_code=trees[r.tree_id].tree_code if r.tree_id in trees else r.tree_id,
                node_code=node_of[r.tree_id].node_code if r.tree_id in node_of else None,
                olives_kg=r.olives_kg,
                oil_liters=r.oil_liters,
                oil_yield_pct=round(r.oil_liters / r.olives_kg * 100, 1) if r.olives_kg else None,
                rank=i,
            )
            for i, r in enumerate(tree_rows, 1)
        ]
        total_olives = round(sum(r.olives_kg for r in records), 1)
        total_oil = round(sum(r.oil_liters for r in records), 1)
        report = HarvestReport(
            farm_id=farm_id,
            farm_name=farm.name,
            season=season,
            generated_at=utc_now(),
            trees_harvested=len(records),
            total_olives_kg=total_olives,
            total_oil_liters=total_oil,
            avg_oil_yield_pct=round(total_oil / total_olives * 100, 1) if total_olives else None,
            best_zone=best.node_code,
            zones=zones,
            trees=tree_yields,
            uniformity_pct=0,
            target_oil_per_tree_l=0,
            potential_gain_l=0,
            plans=[],
            summary="",
            summary_is_ai=False,
            is_simulated=any(r.is_simulated for r in records),
            markdown="",
        )
        report.uniformity_pct, report.target_oil_per_tree_l, report.potential_gain_l, report.plans = self.plans(
            zones, records, trees, node_of, lang
        )
        report.summary = self.rule_summary(report, lang)
        return report

    @staticmethod
    def plans(zones: list[ZoneReport], records: list[HarvestRecord], trees: dict, node_of: dict, lang: Lang):
        """Bring every tree to the level of the best ones: target, gap and what each weaker tree lacks."""
        oils = sorted((r.oil_liters for r in records), reverse=True)
        top = oils[: max(1, len(oils) // 4)]
        target = round(sum(top) / len(top), 2)
        mean = sum(oils) / len(oils)
        sd = (sum((o - mean) ** 2 for o in oils) / len(oils)) ** 0.5
        uniformity = round(max(0.0, 100 - (sd / mean * 100 if mean else 0)), 1)

        best_ids = {r.tree_id for r in sorted(records, key=lambda r: r.oil_liters, reverse=True)[: len(top)]}
        zone_by_code = {z.node_code: z for z in zones}
        best_zones = [zone_by_code[node_of[t].node_code] for t in best_ids if t in node_of and node_of[t].node_code in zone_by_code]
        ref = best_zones[0] if best_zones else (zones[0] if zones else None)
        best_recs = [r for r in records if r.tree_id in best_ids and r.olives_kg]
        ref_yield = sum(r.oil_liters / r.olives_kg * 100 for r in best_recs) / len(best_recs) if best_recs else None

        def item(code: str, cur, tgt, unit: str) -> PlanItem:
            f = lambda x: "—" if x is None else (f"{x:.0f}" if abs(x) >= 10 else f"{x:.1f}")  # noqa: E731
            return PlanItem(code=code, current=cur, target=tgt, unit=unit,
                            lacking=PLAN[code]["lack"][lang].format(cur=f(cur), tgt=f(tgt)),
                            action=PLAN[code]["act"][lang].format(cur=f(cur), tgt=f(tgt)))

        out: list[TreePlan] = []
        gain = 0.0
        for r in records:
            level = r.oil_liters / target * 100 if target else 100
            if level >= 90:
                continue
            gain += target - r.oil_liters
            node = node_of.get(r.tree_id)
            zone = zone_by_code.get(node.node_code) if node else None
            items: list[PlanItem] = []
            if zone is None or zone.conditions.readings == 0:
                items.append(item("no_sensor", None, None, ""))
            elif ref is not None:
                c, b = zone.conditions, ref.conditions
                if (c.dry_days_pct or 0) > (b.dry_days_pct or 0) + 10 or (c.soil_moisture_avg or 0) < (b.soil_moisture_avg or 0) - 5:
                    items.append(item("water", c.soil_moisture_avg, b.soil_moisture_avg, "%"))
                if (c.wet_days_pct or 0) > (b.wet_days_pct or 0) + 10:
                    items.append(item("drainage", c.wet_days_pct, b.wet_days_pct, "%"))
                if c.ec25_avg is not None and (c.ec25_avg >= 4.0 or c.ec25_avg > (b.ec25_avg or 0) + 1.0):
                    items.append(item("salinity", c.ec25_avg, min(b.ec25_avg or 3.0, 3.5), "dS/m"))
                if (c.humid_days or 0) > (b.humid_days or 0) + 15:
                    items.append(item("fungal", c.humid_days, b.humid_days, ""))
                if zone.disease_scans > ref.disease_scans:
                    items.append(item("disease", zone.disease_scans, ref.disease_scans, ""))
            y = r.oil_liters / r.olives_kg * 100 if r.olives_kg else None
            if y is not None and ref_yield is not None and y < ref_yield - 1.5:
                items.append(item("harvest_timing", round(y, 1), round(ref_yield, 1), "L/100 kg"))
            if not items:
                items.append(item("other", None, None, ""))
            out.append(TreePlan(
                tree_id=r.tree_id,
                tree_code=trees[r.tree_id].tree_code if r.tree_id in trees else r.tree_id,
                node_code=node.node_code if node else None,
                oil_liters=r.oil_liters,
                target_oil_liters=target,
                gap_liters=round(target - r.oil_liters, 2),
                level_pct=round(level, 0),
                items=items,
            ))
        out.sort(key=lambda p: p.gap_liters, reverse=True)
        return uniformity, target, round(gain, 1), out

    @staticmethod
    def rule_summary(rep: HarvestReport, lang: Lang) -> str:
        best = next(z for z in rep.zones if z.node_code == rep.best_zone)
        weak = [z for z in rep.zones if z.reasons]
        trees = ", ".join(best.tree_codes)
        if lang == "fr":
            s = f"La zone {best.node_code} ({trees}) a donné le plus d'huile : {best.oil_per_tree_l:.1f} L par arbre."
            if weak:
                s += " " + " ".join(f"{z.node_code} : {z.vs_best_pct:.0f} % de la meilleure — {z.reasons[0].message}" for z in weak)
        elif lang == "ar":
            s = f"المنطقة {best.node_code} ({trees}) أعطت أكثر زيت: {best.oil_per_tree_l:.1f} لتر لكل شجرة."
            if weak:
                s += " " + " ".join(f"{z.node_code}: {z.vs_best_pct:.0f} % من الأفضل — {z.reasons[0].message}" for z in weak)
        else:
            s = f"Zone {best.node_code} ({trees}) gave the most oil: {best.oil_per_tree_l:.1f} L per tree."
            if weak:
                s += " " + " ".join(f"{z.node_code}: {z.vs_best_pct:.0f} % of the best — {z.reasons[0].message}" for z in weak)
        return s

    async def ai_summary(self, rep: HarvestReport, lang: Lang) -> Optional[str]:
        """A short, farmer-friendly analysis written by the assistant from the computed numbers."""
        from app.services.chatbot_service import ChatbotService

        facts = [f"Farm {rep.farm_name}, season {rep.season}: {rep.trees_harvested} trees, {rep.total_olives_kg} kg olives, "
                 f"{rep.total_oil_liters} L oil, average oil yield {rep.avg_oil_yield_pct} L/100 kg. Uniformity {rep.uniformity_pct} %; "
                 f"target {rep.target_oil_per_tree_l} L/tree (best trees); {rep.potential_gain_l} L more oil if all weaker trees reach it."]
        for z in rep.zones:
            c = z.conditions
            facts.append(
                f"Zone {z.node_code} (trees {', '.join(z.tree_codes)}): rank {z.rank}, {z.oil_per_tree_l} L oil/tree "
                f"({z.vs_best_pct:.0f} % of best), oil yield {z.oil_yield_pct} L/100kg; season: soil moisture avg {c.soil_moisture_avg} %, "
                f"dry days {c.dry_days_pct} %, wet days {c.wet_days_pct} %, EC25 {c.ec25_avg} dS/m, hot days {c.hot_days}, "
                f"humid days {c.humid_days}, disease scans {z.disease_scans}. Computed reasons: "
                + ("; ".join(r.message for r in z.reasons) or "best zone")
            )
        question = {
            "fr": "Écris l'analyse de ce rapport de récolte pour l'agriculteur : quelle zone a donné le plus d'huile et pourquoi, "
                  "pourquoi les autres ont donné moins (en citant les paramètres), et comment rendre tous les arbres aussi productifs "
                  "que les meilleurs (actions concrètes pour la prochaine saison, arbre par arbre si utile). "
                  "Maximum 180 mots, sans inventer de chiffres.",
            "ar": "اكتب تحليل تقرير الجني هذا للفلاح: أي منطقة أعطت أكثر زيت ولماذا، ولماذا أعطت المناطق الأخرى أقل (مع ذكر العوامل)، "
                  "وكيف نجعل كل الأشجار تنتج مثل أفضلها (إجراءات عملية للموسم القادم). 180 كلمة كحد أقصى، دون اختراع أرقام.",
            "en": "Write the analysis of this harvest report for the farmer: which zone gave the most oil and why, why the others "
                  "gave less (citing the parameters), and how to make every tree as productive as the best ones (concrete actions "
                  "for next season). Maximum 180 words, do not invent numbers.",
        }[lang]
        try:
            return await ChatbotService()._call_llm(
                user_message=question,
                language=lang,
                context_summary={"harvest_report": " | ".join(facts)},
                rag_docs=[],
                recent_messages=[],
            )
        except Exception:
            logger.exception("AI harvest summary failed")
            return None

    @staticmethod
    def markdown(rep: HarvestReport, lang: Lang) -> str:
        t = {k: v[lang] for k, v in T.items()}
        lines = [f"# {t['title']} — {rep.farm_name}", "", f"**{t['season']} {rep.season}** · {rep.generated_at:%Y-%m-%d}", ""]
        if rep.is_simulated:
            lines += [t["demo"], ""]
        lines += [
            f"## {t['totals']}",
            f"- {t['trees']}: {rep.trees_harvested}",
            f"- {t['olives']}: {rep.total_olives_kg} kg",
            f"- {t['oil']}: {rep.total_oil_liters} L",
            f"- {t['yield']}: {rep.avg_oil_yield_pct} L/100 kg",
            f"- {t['best']}: {rep.best_zone}",
            "",
            f"## {t['summary']}",
            rep.summary,
            "",
            f"## {t['zones']}",
            f"| # | {t['zone']} | {t['tree']} | {t['olives']} (kg) | {t['oil']} (L) | {t['perTree']} (L) | {t['yield']} | {t['vsBest']} |",
            "|---|---|---|---|---|---|---|---|",
        ]
        for z in rep.zones:
            name = z.node_code if z.node_code != NO_NODE else t["noSensor"]
            lines.append(
                f"| {z.rank} | {name} | {', '.join(z.tree_codes)} | {z.olives_kg} | {z.oil_liters} | {z.oil_per_tree_l} | "
                f"{z.oil_yield_pct} | {z.vs_best_pct:.0f} % |"
            )
        weak = [z for z in rep.zones if z.reasons]
        if weak:
            lines += ["", f"## {t['why']}"]
            for z in weak:
                lines.append(f"### {z.node_code if z.node_code != NO_NODE else t['noSensor']} ({z.vs_best_pct:.0f} %)")
                lines += [f"- {r.message}" for r in z.reasons]
        if rep.plans:
            lines += ["", f"## {t['plan']}", t["planIntro"].format(u=rep.uniformity_pct, tgt=rep.target_oil_per_tree_l, g=rep.potential_gain_l)]
            for pl in rep.plans:
                lines.append(f"### {pl.tree_code} — {pl.oil_liters} L → {pl.target_oil_liters} L (+{pl.gap_liters} L)")
                lines += [f"- {it.lacking} **→** {it.action}" for it in pl.items]
        lines += ["", f"## {t['treesTable']}", f"| # | {t['tree']} | {t['zone']} | {t['olives']} (kg) | {t['oil']} (L) | {t['yield']} |", "|---|---|---|---|---|---|"]
        for tr in rep.trees:
            lines.append(f"| {tr.rank} | {tr.tree_code} | {tr.node_code or '—'} | {tr.olives_kg} | {tr.oil_liters} | {tr.oil_yield_pct} |")
        return "\n".join(lines) + "\n"
