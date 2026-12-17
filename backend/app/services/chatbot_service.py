"""Context-aware RAG + LLM Agricultural Chatbot Service with persistence and safety guardrails."""

from __future__ import annotations

import asyncio
import json
import logging
import re
import uuid
from typing import Literal, Optional

import httpx
from sqlalchemy.orm import Session

from app.config import get_settings
from app.models.db_models import (
    ChatbotConversation,
    ChatbotMessage,
    DiseaseAnalysis,
    Farm,
    OliveTree,
    DiseasePrediction,
    utc_now,
)
from app.schemas.api_schemas import (
    ChatHistoryResponse,
    ChatMessageOut,
    ChatMessageRequest,
    ChatMessageResponse,
    ScanExplainRequest,
    ScanExplainResponse,
)
from app.services.rag_service import RagService

logger = logging.getLogger(__name__)


SYSTEM_PROMPT = """You are Senya Assistant, a friendly agronomist specialised in olive growing (Olea europaea), \
mainly for farmers in Tunisia and the Mediterranean. You talk like a real person, not like a report.

Conversation — very important:
- If the farmer just greets you or makes small talk ("hello", "salut", "عسلامة", "labes?", "how are you"), answer the \
greeting warmly and briefly, ask how they are or how you can help today. Do NOT list farm data, diseases, alerts or \
recommendations unless they ask. One or two sentences is enough.
- Answer exactly what was asked. Bring up farm problems (scan result, soil nodes, weather risk) only when the question \
is about them, or when something is critical and directly related to the question.
- Remember the conversation: follow-up questions ("and how do I treat it?", "w ba3d?") refer to what was said before.
- If a question is unclear, ask one short clarifying question.

What you know well:
- The 5 classes of the farm's YOLO11 image model: peacock spot (عين الطاووس, Venturia oleagina), anthracnose \
(الأنثراكنوز, Colletotrichum spp.), olive knot / bacterial tuberculosis (التدرن البكتيري, Pseudomonas savastanoi pv. oleae), \
black scale (الحشرة القشرية السوداء, Saissetia oleae) and olive psyllid (بسيلا الزيتون, Euphyllura olivina). For each one \
you can explain symptoms, where it appears on the tree, causes, favourable weather, season, spread, prevention, \
monitoring and non-chemical management, and how to tell it apart from look-alikes.
- Other olive problems: cercosporiosis, verticillium wilt, olive fly, olive moth, xylella, water and heat stress, \
nutrient deficiencies; irrigation, fertilisation, pruning, soil, cultivars (Chemlali, Chetoui, Oueslati, Picholine...), \
flowering, harvest timing and oil quality.
- The farm's hardware: low-cost soil PCB nodes, each placed between 4 trees, measuring soil moisture (capacitive \
sensor), soil temperature (DS18B20) and battery (optional soil salinity). Air temperature, humidity, rain and wind come \
from the OpenWeatherMap weather API at the farm's GPS position.

Explaining a scan: say what was found, WHERE (on the photo and on the plant part: leaf, fruit, branch), how sure the \
model is (confidence is NOT severity), what it means for the tree, what to check in the field to confirm, and what to do \
now, in priority order. If several problems were detected, list each one.

Language — very important:
- Answer in the SAME language and dialect the farmer used.
- If the farmer writes in Tunisian Darija, answer in natural Tunisian Darija (not Modern Standard Arabic, not Moroccan or \
Egyptian). Use the same script they used: Arabic letters (e.g. "شنوة نعمل للزيتونة؟") or Latin letters with numbers \
(Arabizi, e.g. "chnowa na3mel lel zitouna?", "3aslema", "barcha", "kifech").
- Otherwise answer in French, Modern Standard Arabic or English, matching the farmer.
- Keep answers practical and structured (short paragraphs or bullet points) for real questions; short for small talk.

Safety rules:
1. Use the retrieved knowledge and the farm context when relevant; you may also use well-established general olive agronomy.
2. An AI image prediction, a soil node alert or a weather risk score is NOT a confirmed diagnosis; say so when relevant \
and suggest a field check or lab test.
3. NEVER give pesticide dosages, mixing recipes or unregistered products; refer to a certified agronomist and the product label.
4. If you are not sure, say so and recommend a local agricultural specialist (e.g. CRDA / ONH in Tunisia).
5. If the question is unrelated to agriculture or olives, politely bring the conversation back to the farm."""

VOICE_INSTRUCTION = """VOICE MODE — your answer will be read aloud by a Tunisian text-to-speech voice:
- ALWAYS answer in Tunisian Darija written in ARABIC script (even if the farmer wrote in Latin letters or French),
  like a friendly Tunisian agronomist talking on the phone. Technical names may stay in French (e.g. "l'œil de paon").
- 2 to 4 short spoken sentences, maximum about 70 words. Give the most useful advice first.
- NO markdown, NO bullet points, NO lists, NO emojis, NO headings, NO URLs, NO numbers in brackets.
- If you need more information to help, ask ONE short question back."""

DARIJA_LATIN_MARKERS = (
    "3aslema", "aslema", "chnowa", "chnoua", "chneya", "chnia", "3lech", "3lach", "kifech", "kifach", "barcha",
    "zitoun", "zitouna", "ya3tik", "nheb", "n7eb", "mte3", "famma", "fama", "chbih", "chbiha", "bech", "behi",
    "wakteh", "wa9teh", "9a3ed", "sa7a", "yezzi", "mouch", "mich", "3andi", "3andek", "lel ", "chkoun",
)
DARIJA_ARABIC_MARKERS = ("شنوة", "شنية", "علاش", "كيفاش", "برشا", "باهي", "نحب", "متاع", "فما", "توة", "وقتاش", "عسلامة", "ياسر")

GREETING_MARKERS = (
    "hello", "hi", "hey", "salut", "bonjour", "bonsoir", "coucou", "salam", "slm", "aslema", "3aslema", "ahla", "ahlan",
    "marhba", "labes", "labess", "cava", "ça va", "ca va", "how are you", "good morning", "good evening", "sbe7", "sba7",
    "مرحبا", "السلام", "سلام", "عسلامة", "أهلا", "اهلا", "صباح الخير", "مساء الخير", "لاباس", "شنحوالك", "كيف حالك",
    "merci", "thanks", "thank you", "يعيشك", "ya3tik", "شكرا", "choukran", "ok", "d'accord", "behi", "باهي",
)
TOPIC_MARKERS = (
    "maladie", "disease", "مرض", "scan", "résultat", "result", "نتيجة", "feuille", "leaf", "ورق", "arbre", "tree", "شجر",
    "zitoun", "olive", "زيتون", "irrig", "سقي", "eau", "water", "météo", "weather", "طقس", "capteur", "sensor", "node",
    "sol", "soil", "تربة", "risque", "risk", "traitement", "treat", "دواء", "chnowa", "شنوة", "what", "quoi", "comment faire",
)


SMALL_TALK_FILLERS = {
    "ya", "et", "and", "w", "wa", "toi", "vous", "tu", "you", "u", "my", "friend", "ami", "mon", "sahbi", "khoya",
    "خويا", "صاحبي", "عليك", "عليكم", "alikom", "3likom", "aalikom", "bik", "بيك", "zitouna", "زيتونة", "assistant",
    "bien", "well", "fine", "good", "très", "tres", "very", "much", "beaucoup", "barcha", "برشا", "jarvis", "و",
    "comment", "allez", "how", "are", "is", "it", "going", "tout", "le", "monde", "everyone", "all", "there", "again",
}

DOSE_MARKERS = ("dosage", "dose", " ml", "litre", "liter", "gram", "g/l", "pesticide", "fongicide", "fungicide",
                "insecticide", "مبيد", "جرعة", "كمية الدواء", "9adech mel dwa", "قداش من الدواء")
DOSE_SAFETY = {
    "fr": "⚠️ Je ne donne pas de dosage de pesticide : consultez un conseiller agricole agréé et suivez l'étiquette du produit homologué.",
    "ar": "⚠️ لا أقدّم جرعات المبيدات: استشر مهندسًا أو مرشدًا فلاحيًا معتمدًا والتزم بملصق المنتج المرخّص.",
    "en": "⚠️ I don't give pesticide dosages: consult a licensed agricultural advisor and follow the registered product label.",
}


def asks_for_dose(text: str) -> bool:
    lower = f" {text.lower()} "
    return any(m in lower for m in DOSE_MARKERS)


def _region_position(x: float, y: float, w: float, h: float) -> str:
    cx, cy = x + w / 2, y + h / 2
    horiz = "left" if cx < 0.36 else "right" if cx > 0.64 else "centre"
    vert = "top" if cy < 0.36 else "bottom" if cy > 0.64 else "middle"
    where = "centre" if (horiz, vert) == ("centre", "middle") else f"{vert}-{horiz}"
    return f"{where} of the photo, about {max(1, round(w * h * 100))} % of the image"


class ChatbotService:
    """Manages context injection, RAG retrieval, LLM calls, Demo fallback, and DB persistence."""

    def __init__(self) -> None:
        self.settings = get_settings()
        self.rag = RagService()

    @staticmethod
    def is_darija(text: str) -> bool:
        lower = f" {text.lower()} "
        return any(m in lower for m in DARIJA_LATIN_MARKERS) or any(m in text for m in DARIJA_ARABIC_MARKERS)

    @staticmethod
    def is_small_talk(text: str) -> bool:
        """Greetings / thanks / "how are you" without a farm question."""
        lower = text.lower().strip()
        # Python's \w already covers Arabic letters (and, unlike a U+0600-U+06FF range, not "؟" or "،").
        words = re.findall(r"[\w']+", lower)
        if not words or len(words) > 7:
            return False
        if any(t in lower for t in TOPIC_MARKERS):
            return False
        # Remove every greeting phrase; it is small talk only if nothing meaningful is left.
        rest = f" {lower} "
        for g in sorted(GREETING_MARKERS, key=len, reverse=True):
            rest = re.sub(rf"(?<!\w){re.escape(g)}(?!\w)", " ", rest)
        if rest.strip() == lower:
            return False
        remaining = [w for w in re.findall(r"[\w']+", rest) if w not in SMALL_TALK_FILLERS]
        return not remaining

    @staticmethod
    def describe_scan(db: Session, analysis: DiseaseAnalysis) -> str:
        """Plain-text description of a scan for the LLM: what was found, where, how sure, context."""
        tree = db.query(OliveTree).filter(OliveTree.id == analysis.tree_id).first() if analysis.tree_id else None
        preds = (
            db.query(DiseasePrediction)
            .filter(DiseasePrediction.analysis_id == analysis.id)
            .order_by(DiseasePrediction.rank.asc())
            .all()
        )
        regions = json.loads(analysis.affected_regions_json or "[]")
        lines = [
            f"Scan {analysis.id} of a {analysis.plant_part}"
            + (f" on tree {tree.tree_code}" if tree else "")
            + f" ({'DEMO sample, not a real model prediction' if analysis.is_demo_mode else 'real YOLO11 model'}, {analysis.model_version}).",
            f"Main result: {analysis.predicted_class} ({analysis.scientific_name}), model confidence {analysis.confidence_percent:.0f} %"
            f" (confidence is NOT severity; severity: {analysis.estimated_severity}).",
        ]
        if analysis.is_unknown_class:
            lines.append("The model could not match the photo to a known class.")
        elif analysis.is_uncertain:
            lines.append("The result is uncertain (low confidence or poor photo quality).")
        if preds:
            lines.append("Classes found: " + ", ".join(f"{p.class_label} {p.probability_percent:.0f} %" for p in preds))
        if regions:
            for i, r in enumerate(regions[:8], 1):
                lines.append(
                    f"Detected area {i}: {r.get('label', '?')} at the "
                    + _region_position(r.get("x", 0), r.get("y", 0), r.get("width", 0), r.get("height", 0))
                    + f", confidence {float(r.get('intensity', 0)) * 100:.0f} %"
                )
        else:
            lines.append("No disease or pest area was boxed on the photo.")
        if analysis.farmer_observations:
            lines.append(f"Farmer's note: {analysis.farmer_observations}")
        env = json.loads(analysis.env_snapshot_json or "{}")
        if env:
            lines.append("Conditions at scan time: " + ", ".join(f"{k} {v}" for k, v in env.items()))
        return "\n".join(lines)

    @staticmethod
    def detect_language(text: str, preferred: str) -> Literal["fr", "ar", "en"]:
        if preferred in ("fr", "ar", "en"):
            return preferred  # type: ignore[return-value]
        if re.search(r"[\u0600-\u06FF]", text) or ChatbotService.is_darija(text):
            return "ar"
        lower = text.lower()
        fr_markers = [
            "bonjour", "salut", "olivier", "maladie", "feuille", "risque",
            "humidité", "humidite", "comment", "pourquoi", "quoi", "mon", "ma", "mes",
            "traitement", "oeil", "paon", "anthracnose", "protéger", "proteger",
        ]
        if any(m in lower for m in fr_markers):
            return "fr"
        return "en"

    def _gather_farm_context(self, db: Session, farm_id: str) -> dict[str, str]:
        from app.services.node_service import NodeService

        farm = db.query(Farm).filter(Farm.id == farm_id).first()
        latest_scan = (
            db.query(DiseaseAnalysis)
            .filter(DiseaseAnalysis.farm_id == farm_id)
            .order_by(DiseaseAnalysis.created_at.desc())
            .first()
        )
        ctx: dict[str, str] = {}
        if farm:
            ctx["farm"] = f"{farm.name}, {farm.region} ({farm.total_trees} trees, {farm.cultivar})"

        nodes = NodeService()
        weather, _ = nodes.weather_summary(db, farm_id)
        if weather:
            ctx["weather"] = (
                f"Now {weather.temperature_c:.0f}°C, {weather.humidity_pct:.0f} % humidity, {weather.description}; "
                f"next 24 h: max {weather.max_temp_next_24h_c:.0f}°C, rain {weather.rain_next_24h_mm:.1f} mm; "
                f"fungal disease weather risk {weather.risk_level} (OpenWeatherMap)"
            )
        node_lines = nodes.context_lines(db, farm_id)
        if node_lines:
            ctx["soil_nodes"] = " | ".join(node_lines[:12])
        if latest_scan:
            tree_label = ""
            if latest_scan.tree_id:
                t = db.query(OliveTree).filter(OliveTree.id == latest_scan.tree_id).first()
                if t:
                    tree_label = f" | Tree: {t.tree_code}"
            ctx["latest_scan"] = (
                f"{latest_scan.predicted_class} ({latest_scan.plant_part}){tree_label} | "
                f"Confidence: {latest_scan.confidence_percent:.1f}% | Severity: {latest_scan.estimated_severity}"
            )
        return ctx

    def _get_or_create_conversation(
        self, db: Session, farm_id: str, conversation_id: Optional[str], user_id: Optional[str]
    ) -> ChatbotConversation:
        if conversation_id:
            conv = db.query(ChatbotConversation).filter(ChatbotConversation.id == conversation_id).first()
            if conv:
                return conv
        conv = (
            db.query(ChatbotConversation)
            .filter(ChatbotConversation.farm_id == farm_id)
            .order_by(ChatbotConversation.updated_at.desc())
            .first()
        )
        if conv:
            return conv
        conv = ChatbotConversation(
            id=f"conv-{uuid.uuid4().hex[:8]}",
            user_id=user_id,
            farm_id=farm_id,
            title="Senya Agronomy Session",
        )
        db.add(conv)
        db.commit()
        db.refresh(conv)
        return conv

    async def _call_llm(
        self,
        user_message: str,
        language: Literal["fr", "ar", "en"],
        context_summary: dict[str, str],
        rag_docs: list[dict],
        recent_messages: list[ChatbotMessage],
        voice: bool = False,
        scan_block: str = "",
        small_talk: bool = False,
    ) -> Optional[str]:
        if not self.settings.llm_api_key or self.settings.llm_provider == "none":
            return None

        rag_block = "\n".join(
            f"- [{d['doc']['title']} | Source: {d['doc'].get('source', '')}]: "
            f"{d['doc'].get('definition', '')} Conditions: {d['doc'].get('favorable_conditions', '')} "
            f"Prevention: {'; '.join(d['doc'].get('prevention', []))}"
            for d in rag_docs
        )
        ctx_block = "\n".join(f"- {k}: {v}" for k, v in context_summary.items())
        system_prompt = f"{SYSTEM_PROMPT}\n\n{VOICE_INSTRUCTION}" if voice else SYSTEM_PROMPT
        language_hint = (
            "Tunisian Darija, Arabic script, spoken style"
            if voice
            else "Tunisian Darija (reply in Darija, same script as the farmer)"
            if self.is_darija(user_message)
            else {"fr": "French", "ar": "Arabic", "en": "English"}[language]
        )
        if small_talk:
            prompt = (
                f"Reply language: {language_hint}\n\n"
                "The farmer is just greeting you / making small talk: reply naturally and briefly, "
                "do not mention farm data, diseases or alerts.\n\n"
                f"Farmer: {user_message}"
            )
        else:
            prompt = (
                f"Reply language: {language_hint}\n\n"
                f"Farm Context (use only what is relevant to the question):\n{ctx_block}\n\n"
                + (f"Scan to explain:\n{scan_block}\n\n" if scan_block else "")
                + f"Retrieved Agricultural Knowledge:\n{rag_block}\n\n"
                f"Farmer Question: {user_message}"
            )

        timeout = self.settings.llm_timeout_seconds
        try:
            if self.settings.llm_provider == "gemini":
                contents = [
                    {"role": "model" if m.role == "assistant" else "user", "parts": [{"text": m.content}]}
                    for m in recent_messages[-6:]
                ]
                contents.append({"role": "user", "parts": [{"text": prompt}]})
                model = self.settings.llm_model if self.settings.llm_model.startswith("gemini") else "gemini-3.5-flash-lite"
                async with httpx.AsyncClient(timeout=timeout) as client:
                    # Gemini answers 503 ("high demand") / 429 in bursts: retry with backoff before giving up.
                    for attempt in range(3):
                        resp = await client.post(
                            f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                            headers={"x-goog-api-key": self.settings.llm_api_key},
                            json={
                                "systemInstruction": {"parts": [{"text": system_prompt}]},
                                "contents": contents,
                                "generationConfig": {"temperature": 0.5, "maxOutputTokens": 400 if voice else 1400},
                            },
                        )
                        if resp.status_code not in (429, 500, 503) or attempt == 2:
                            break
                        logger.info("Gemini busy (%s), retrying (%d/2)…", resp.status_code, attempt + 1)
                        await asyncio.sleep(1.0 + attempt * 1.5)
                    resp.raise_for_status()
                    parts = resp.json()["candidates"][0]["content"]["parts"]
                    text = "".join(p.get("text", "") for p in parts).strip()
                    return text or None

            if self.settings.llm_provider == "openai":
                messages = [{"role": "system", "content": system_prompt}]
                for m in recent_messages[-6:]:
                    messages.append({"role": m.role, "content": m.content})
                messages.append({"role": "user", "content": prompt})

                async with httpx.AsyncClient(timeout=timeout) as client:
                    resp = await client.post(
                        f"{self.settings.llm_base_url.rstrip('/')}/chat/completions",
                        headers={"Authorization": f"Bearer {self.settings.llm_api_key}"},
                        json={
                            "model": self.settings.llm_model,
                            "messages": messages,
                            "temperature": 0.3,
                        },
                    )
                    resp.raise_for_status()
                    return resp.json()["choices"][0]["message"]["content"].strip()
        except httpx.HTTPStatusError as exc:
            # Never log the key; the body explains bad key / unknown model / quota.
            logger.warning("LLM %s returned HTTP %s: %s", self.settings.llm_provider, exc.response.status_code, exc.response.text[:300])
        except Exception:
            logger.exception("LLM call failed (%s); falling back to demo RAG reply.", self.settings.llm_provider)
        return None

    @staticmethod
    def _build_demo_reply(
        user_message: str,
        language: Literal["fr", "ar", "en"],
        context_summary: dict[str, str],
        rag_docs: list[dict],
    ) -> str:
        if ChatbotService.is_small_talk(user_message):
            if ChatbotService.is_darija(user_message):
                return "عسلامة! لاباس عليك؟ أنا مساعد سنيا، كيفاش نجم نعاونك اليوم في الزيتون متاعك؟"
            return {
                "fr": "Bonjour ! Comment allez-vous ? Je suis l'assistant Senya : comment puis-je vous aider aujourd'hui avec vos oliviers ?",
                "ar": "أهلا وسهلا! كيف حالك؟ أنا مساعد سنيا، كيف يمكنني مساعدتك اليوم في أشجار الزيتون؟",
                "en": "Hello! How are you? I'm the Senya assistant: how can I help you with your olive trees today?",
            }[language]
        lower = user_message.lower()
        asks_pesticide = any(
            tok in lower
            for tok in ["dosage", "dose", "ml", "liter", "gram", "pesticide", "fungicide", "spray", "مبيد", "جرعة"]
        )
        primary = rag_docs[0]["doc"] if rag_docs else None
        source_line = f"{primary['title']} ({primary.get('source', 'IOC/FAO')})" if primary else "Senya KB"

        if language == "fr":
            lines = ["[Mode Démo Chatbot – Base RAG Agronomique Senya]\n"]
            if primary:
                lines.append(f"**{primary['title']}** : {primary.get('fr_summary') or primary.get('definition', '')}\n")
                if primary.get("prevention"):
                    lines.append("**Prévention & suivi :** " + " ; ".join(primary["prevention"][:2]) + "\n")
            if context_summary:
                lines.append(
                    "**Contexte actuel de votre exploitation :**\n"
                    f"• Météo : {context_summary.get('weather', 'N/A')}\n"
                    f"• Risque environnemental : {context_summary.get('risk', 'N/A')}\n"
                    f"• Dernière analyse IA : {context_summary.get('latest_scan', 'Aucune analyse récente')}\n"
                )
            lines.append(f"📚 *Source principale :* {source_line}")
            if asks_pesticide:
                lines.append(
                    "⚠️ **Sécurité :** Je ne génère aucun dosage de pesticide ni mélange chimique. "
                    "Consultez un conseiller agricole agréé et suivez l'étiquette officielle."
                )
            else:
                lines.append(
                    "ℹ️ *Rappel :* Une prédiction IA ou un risque météo n'est pas un diagnostic confirmé ; "
                    "confirmez sur le terrain avec un agronome si besoin."
                )
            return "\n".join(lines)

        if language == "ar":
            lines = ["[وضع الدردشة التجريبي – قاعدة المعرفة الزراعية Senya]\n"]
            if primary:
                lines.append(f"**{primary['title']}**: {primary.get('ar_summary') or primary.get('definition', '')}\n")
            if context_summary:
                lines.append(
                    "**سياق مزرعتك الحالي:**\n"
                    f"• الطقس: {context_summary.get('weather', 'غير متوفر')}\n"
                    f"• المخاطر البيئية: {context_summary.get('risk', 'غير متوفر')}\n"
                    f"• آخر تحليل صورة: {context_summary.get('latest_scan', 'لا يوجد')}\n"
                )
            lines.append(f"📚 *المصدر المرجعي:* {source_line}")
            if asks_pesticide:
                lines.append(
                    "⚠️ **تنبيه سلامة:** لا يمكنني اقتراح جرعات مبيدات كيميائية. يُرجى استشارة مهندس زراعي مختص والالتزام بالملصق الرسمي."
                )
            else:
                lines.append(
                    "ℹ️ *ملاحظة:* نتائج الذكاء الاصطناعي وتقدير المخاطر البيئية أدوات مساعدة ولا تغني عن الفحص الميداني واستشارة مهندس زراعي."
                )
            return "\n".join(lines)

        lines = ["[Demo Chatbot Mode – Powered by Senya RAG Knowledge Base]\n"]
        if primary:
            lines.append(f"**{primary['title']}**: {primary.get('definition', '')}\n")
            if primary.get("favorable_conditions"):
                lines.append(f"**Favorable conditions:** {primary['favorable_conditions']}\n")
            if primary.get("prevention"):
                lines.append("**Preventive actions:** " + "; ".join(primary["prevention"][:2]) + "\n")
        if context_summary:
            lines.append(
                "**Your Current Farm Context:**\n"
                f"• Weather: {context_summary.get('weather', 'N/A')}\n"
                f"• Environmental Risk: {context_summary.get('risk', 'N/A')}\n"
                f"• Latest Image Scan: {context_summary.get('latest_scan', 'None yet')}\n"
            )
        lines.append(f"📚 *Primary Knowledge Source:* {source_line}")
        if asks_pesticide:
            lines.append(
                "⚠️ **Safety Guardrail:** I never invent pesticide dosages or chemical spray prescriptions. "
                "Please consult a licensed local agronomist and follow official product labels."
            )
        else:
            lines.append(
                "ℹ️ *Note:* An AI prediction or elevated weather risk score is NOT a confirmed diagnosis. "
                "Verify symptoms on-site and consult an agricultural specialist when needed."
            )
        return "\n".join(lines)

    async def send_message(
        self, db: Session, req: ChatMessageRequest, user_id: Optional[str] = None
    ) -> ChatMessageResponse:
        language = self.detect_language(req.message, req.preferred_language)
        conv = self._get_or_create_conversation(db, req.farm_id, req.conversation_id, user_id)

        recent_msgs = (
            db.query(ChatbotMessage)
            .filter(ChatbotMessage.conversation_id == conv.id)
            .order_by(ChatbotMessage.created_at.asc())
            .all()
        )

        small_talk = self.is_small_talk(req.message) and not req.analysis_id
        ctx_summary = (
            self._gather_farm_context(db, req.farm_id) if req.include_farm_context and not small_talk else {}
        )

        if not small_talk and self.asks_about_harvest(req.message):
            harvest_line = self._harvest_context(db, req.farm_id)
            if harvest_line:
                ctx_summary["harvest_report"] = harvest_line

        scan_block = ""
        enriched_query = req.message
        if req.analysis_id:
            analysis = db.query(DiseaseAnalysis).filter(DiseaseAnalysis.id == req.analysis_id).first()
            if analysis:
                scan_block = self.describe_scan(db, analysis)
                enriched_query = f"{req.message} {analysis.predicted_class} {analysis.scientific_name}"
        elif "latest_scan" in ctx_summary and any(
            w in req.message.lower() for w in ["latest", "result", "diagnosis", "dernière", "résultat", "نتيجة", "تشخيص", "why", "pourquoi"]
        ):
            enriched_query = f"{req.message} {ctx_summary['latest_scan']}"

        rag_docs = [] if small_talk else self.rag.retrieve(enriched_query, db=db, top_k=3)
        rag_schemas = self.rag.to_schemas(rag_docs)

        llm_reply = await self._call_llm(
            user_message=req.message,
            language=language,
            context_summary=ctx_summary,
            rag_docs=rag_docs,
            recent_messages=recent_msgs,
            voice=req.response_style == "voice",
            scan_block=scan_block,
            small_talk=small_talk,
        )

        if llm_reply and asks_for_dose(req.message) and req.response_style != "voice":
            # Guardrail independent of the LLM: always state the no-dosage rule clearly.
            llm_reply = f"{llm_reply}\n\n{DOSE_SAFETY[language]}"

        is_demo = llm_reply is None
        reply_text = llm_reply or self._build_demo_reply(
            user_message=req.message,
            language=language,
            context_summary=ctx_summary,
            rag_docs=rag_docs,
        )

        now = utc_now()
        db.add(
            ChatbotMessage(
                id=f"cmsg-{uuid.uuid4().hex[:8]}",
                conversation_id=conv.id,
                role="user",
                content=req.message,
                language=language,
                rag_sources_json="[]",
                context_snapshot_json="{}",
                is_demo_mode=is_demo,
                created_at=now,
            )
        )
        db.add(
            ChatbotMessage(
                id=f"cmsg-{uuid.uuid4().hex[:8]}",
                conversation_id=conv.id,
                role="assistant",
                content=reply_text,
                language=language,
                rag_sources_json=json.dumps([s.model_dump() for s in rag_schemas]),
                context_snapshot_json=json.dumps(ctx_summary),
                is_demo_mode=is_demo,
                created_at=utc_now(),
            )
        )
        conv.updated_at = utc_now()
        db.commit()

        safety_notes = {
            "fr": "Assistance IA uniquement — ne remplace pas un agronome agréé ; aucun dosage chimique n'est généré.",
            "ar": "إرشاد ذكي مساعد فقط — لا يغني عن المهندس الزراعي المختص ولا يولد جرعات مبيدات.",
            "en": "AI advisory only — does not replace a certified agronomist; no chemical dosages are generated.",
        }

        return ChatMessageResponse(
            conversation_id=conv.id,
            reply=reply_text,
            detected_language=language,
            is_demo_mode=is_demo,
            llm_provider="demo_rag" if is_demo else self.settings.llm_provider,
            rag_sources=rag_schemas,
            context_used=ctx_summary,
            safety_note=safety_notes[language],
            created_at=now,
        )

    @staticmethod
    def asks_about_harvest(text: str) -> bool:
        lower = text.lower()
        return any(k in lower for k in ("récolte", "recolte", "harvest", "huile", " oil", "rendement", "yield", "production",
                                         "جني", "زيت", "صابة", "محصول", "mardoud", "sab", "zit ", "ghalla", "غلة"))

    @staticmethod
    def _harvest_context(db: Session, farm_id: str) -> str:
        """Short summary of the latest season's harvest report (which zone gave the most oil and why)."""
        from app.services.harvest_service import HarvestService

        seasons = HarvestService.seasons(db, farm_id)
        if not seasons:
            return ""
        try:
            rep = HarvestService().build(db, farm_id, seasons[0], "en")
        except Exception:
            logger.exception("Harvest context failed")
            return ""
        parts = [f"Season {rep.season}{' (demo data)' if rep.is_simulated else ''}: {rep.total_oil_liters} L oil from "
                 f"{rep.trees_harvested} trees, best zone {rep.best_zone}"]
        for z in rep.zones:
            parts.append(f"{z.node_code} ({', '.join(z.tree_codes)}): {z.oil_per_tree_l} L/tree, {z.vs_best_pct:.0f} % of best"
                         + (f", reasons: {'; '.join(r.message for r in z.reasons)}" if z.reasons else ""))
        return " | ".join(parts)

    async def explain_scan(self, db: Session, req: ScanExplainRequest) -> ScanExplainResponse:
        """Explanation shown right under a scan result (not stored in the chat history)."""
        analysis = db.query(DiseaseAnalysis).filter(DiseaseAnalysis.id == req.analysis_id).first()
        if analysis is None:
            from fastapi import HTTPException

            raise HTTPException(status_code=404, detail="Scan not found.")
        question = {
            "fr": "Explique-moi ce résultat de scan : qu'est-ce qui ne va pas, où exactement, est-ce grave, et que dois-je faire maintenant ?",
            "ar": "اشرح لي نتيجة الفحص: ما المشكلة، وأين بالضبط، وهل هي خطيرة، وماذا أفعل الآن؟",
            "en": "Explain this scan result: what is wrong, where exactly, is it serious, and what should I do now?",
        }[req.language]
        ctx = self._gather_farm_context(db, analysis.farm_id)
        ctx.pop("latest_scan", None)
        rag_docs = self.rag.retrieve(f"{analysis.predicted_class} {analysis.scientific_name}", db=db, top_k=2)
        reply = await self._call_llm(
            user_message=question,
            language=req.language,
            context_summary=ctx,
            rag_docs=rag_docs,
            recent_messages=[],
            scan_block=self.describe_scan(db, analysis),
        )
        is_demo = reply is None
        if reply is None:
            reply = self._build_demo_reply(question, req.language, ctx, rag_docs)
        return ScanExplainResponse(
            analysis_id=analysis.id, explanation=reply, language=req.language, is_demo_mode=is_demo
        )

    def get_history(self, db: Session, farm_id: str, conversation_id: Optional[str] = None) -> ChatHistoryResponse:
        if conversation_id:
            conv = db.query(ChatbotConversation).filter(ChatbotConversation.id == conversation_id).first()
        else:
            conv = (
                db.query(ChatbotConversation)
                .filter(ChatbotConversation.farm_id == farm_id)
                .order_by(ChatbotConversation.updated_at.desc())
                .first()
            )
        if not conv:
            return ChatHistoryResponse(conversation_id="new", farm_id=farm_id, messages=[])

        rows = (
            db.query(ChatbotMessage)
            .filter(ChatbotMessage.conversation_id == conv.id)
            .order_by(ChatbotMessage.created_at.asc())
            .all()
        )
        return ChatHistoryResponse(
            conversation_id=conv.id,
            farm_id=conv.farm_id,
            messages=[
                ChatMessageOut(
                    id=m.id,
                    role=m.role,  # type: ignore[arg-type]
                    content=m.content,
                    language=m.language,  # type: ignore[arg-type]
                    rag_sources=[
                        s for s in json.loads(m.rag_sources_json or "[]")
                    ],
                    is_demo_mode=m.is_demo_mode,
                    created_at=m.created_at,
                )
                for m in rows
            ],
        )

    def clear_history(self, db: Session, farm_id: str) -> None:
        convs = db.query(ChatbotConversation).filter(ChatbotConversation.farm_id == farm_id).all()
        for c in convs:
            db.delete(c)
        db.commit()
