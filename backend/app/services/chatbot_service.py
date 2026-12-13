"""Context-aware RAG + LLM Agricultural Chatbot Service with persistence and safety guardrails."""

from __future__ import annotations

import json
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
    RiskAssessment,
    SensorMeasurement,
    utc_now,
)
from app.schemas.api_schemas import ChatHistoryResponse, ChatMessageOut, ChatMessageRequest, ChatMessageResponse
from app.services.rag_service import RagService


SYSTEM_PROMPT = """You are OliveShield AI Assistant, an agricultural assistant specialized in olive cultivation (Olea europaea).
Strict rules:
1. Ground answers in the retrieved RAG agricultural documents and the farmer's application context (latest scan, confidence, tree ID, sensor readings, risk assessment).
2. Reply in the requested language (French, Arabic, or English).
3. NEVER present an AI image prediction as a confirmed laboratory diagnosis; explain uncertainty.
4. NEVER invent pesticide dosages, chemical spray recipes, or unregistered chemical recommendations.
5. If reliable scientific information is unavailable in the retrieved context, state clearly that you do not have enough reliable information and recommend consulting an agricultural specialist."""


class ChatbotService:
    """Manages context injection, RAG retrieval, LLM calls, Demo fallback, and DB persistence."""

    def __init__(self) -> None:
        self.settings = get_settings()
        self.rag = RagService()

    @staticmethod
    def detect_language(text: str, preferred: str) -> Literal["fr", "ar", "en"]:
        if preferred in ("fr", "ar", "en"):
            return preferred  # type: ignore[return-value]
        if re.search(r"[\u0600-\u06FF]", text):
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
        farm = db.query(Farm).filter(Farm.id == farm_id).first()
        latest_meas = (
            db.query(SensorMeasurement)
            .filter(SensorMeasurement.farm_id == farm_id)
            .order_by(SensorMeasurement.recorded_at.desc())
            .first()
        )
        latest_scan = (
            db.query(DiseaseAnalysis)
            .filter(DiseaseAnalysis.farm_id == farm_id)
            .order_by(DiseaseAnalysis.created_at.desc())
            .first()
        )
        latest_risk = (
            db.query(RiskAssessment)
            .filter(RiskAssessment.farm_id == farm_id)
            .order_by(RiskAssessment.created_at.desc())
            .first()
        )

        ctx: dict[str, str] = {}
        if farm:
            ctx["farm"] = f"{farm.name} ({farm.total_trees} trees, {farm.cultivar})"
        if latest_meas:
            tag = "Simulated" if latest_meas.is_simulated else "Live ESP32"
            ctx["sensors"] = (
                f"Temp {latest_meas.temperature_c}°C, Humidity {latest_meas.humidity_pct}%, "
                f"Soil Moisture {latest_meas.soil_moisture_pct}%, Leaf Wetness {latest_meas.leaf_wetness_hours}h ({tag})"
            )
        if latest_risk:
            ctx["risk"] = f"{latest_risk.risk_level} ({latest_risk.risk_score:.0f}/100 environmental suitability)"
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
            title="OliveShield Agronomy Session",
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
        prompt = (
            f"Language: {language}\n\n"
            f"Farm Context:\n{ctx_block}\n\n"
            f"Retrieved Agricultural Knowledge:\n{rag_block}\n\n"
            f"Farmer Question: {user_message}"
        )

        try:
            if self.settings.llm_provider == "openai":
                messages = [{"role": "system", "content": SYSTEM_PROMPT}]
                for m in recent_messages[-4:]:
                    messages.append({"role": m.role, "content": m.content})
                messages.append({"role": "user", "content": prompt})

                async with httpx.AsyncClient(timeout=20.0) as client:
                    resp = await client.post(
                        f"{self.settings.llm_base_url.rstrip('/')}/chat/completions",
                        headers={"Authorization": f"Bearer {self.settings.llm_api_key}"},
                        json={
                            "model": self.settings.llm_model,
                            "messages": messages,
                            "temperature": 0.25,
                        },
                    )
                    resp.raise_for_status()
                    return resp.json()["choices"][0]["message"]["content"].strip()
        except Exception:
            return None
        return None

    @staticmethod
    def _build_demo_reply(
        user_message: str,
        language: Literal["fr", "ar", "en"],
        context_summary: dict[str, str],
        rag_docs: list[dict],
    ) -> str:
        lower = user_message.lower()
        asks_pesticide = any(
            tok in lower
            for tok in ["dosage", "dose", "ml", "liter", "gram", "pesticide", "fungicide", "spray", "مبيد", "جرعة"]
        )
        primary = rag_docs[0]["doc"] if rag_docs else None
        source_line = f"{primary['title']} ({primary.get('source', 'IOC/FAO')})" if primary else "OliveShield KB"

        if language == "fr":
            lines = ["[Mode Démo Chatbot – Base RAG Agronomique OliveShield]\n"]
            if primary:
                lines.append(f"**{primary['title']}** : {primary.get('fr_summary') or primary.get('definition', '')}\n")
                if primary.get("prevention"):
                    lines.append("**Prévention & suivi :** " + " ; ".join(primary["prevention"][:2]) + "\n")
            if context_summary:
                lines.append(
                    "**Contexte actuel de votre exploitation :**\n"
                    f"• Capteurs : {context_summary.get('sensors', 'N/A')}\n"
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
            lines = ["[وضع الدردشة التجريبي – قاعدة المعرفة الزراعية OliveShield]\n"]
            if primary:
                lines.append(f"**{primary['title']}**: {primary.get('ar_summary') or primary.get('definition', '')}\n")
            if context_summary:
                lines.append(
                    "**سياق مزرعتك الحالي:**\n"
                    f"• المستشعرات: {context_summary.get('sensors', 'غير متوفر')}\n"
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

        lines = ["[Demo Chatbot Mode – Powered by OliveShield RAG Knowledge Base]\n"]
        if primary:
            lines.append(f"**{primary['title']}**: {primary.get('definition', '')}\n")
            if primary.get("favorable_conditions"):
                lines.append(f"**Favorable conditions:** {primary['favorable_conditions']}\n")
            if primary.get("prevention"):
                lines.append("**Preventive actions:** " + "; ".join(primary["prevention"][:2]) + "\n")
        if context_summary:
            lines.append(
                "**Your Current Farm Context:**\n"
                f"• Sensors: {context_summary.get('sensors', 'N/A')}\n"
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

        # If user asks about latest diagnosis / risk / sensors, boost retrieval keywords
        enriched_query = req.message
        ctx_summary = self._gather_farm_context(db, req.farm_id) if req.include_farm_context else {}
        if "latest_scan" in ctx_summary and any(
            w in req.message.lower() for w in ["latest", "result", "diagnosis", "dernière", "résultat", "نتيجة", "تشخيص", "why", "pourquoi"]
        ):
            enriched_query = f"{req.message} {ctx_summary['latest_scan']}"

        rag_docs = self.rag.retrieve(enriched_query, db=db, top_k=3)
        rag_schemas = self.rag.to_schemas(rag_docs)

        llm_reply = await self._call_llm(
            user_message=req.message,
            language=language,
            context_summary=ctx_summary,
            rag_docs=rag_docs,
            recent_messages=recent_msgs,
        )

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
