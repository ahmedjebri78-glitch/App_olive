"""Retrieval-Augmented Generation (RAG) retriever backed by curated olive agronomy documents."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Optional

from sqlalchemy.orm import Session

from app.models.db_models import AgriculturalKnowledgeDocument
from app.schemas.api_schemas import RagSourceOut


class RagService:
    """Retrieves ranked scientific olive agronomy documents from the knowledge base."""

    def __init__(self, kb_path: Optional[Path] = None) -> None:
        self.kb_path = kb_path or (
            Path(__file__).resolve().parent.parent / "knowledge_base" / "olive_knowledge_base.json"
        )

    @staticmethod
    def _tokenize(text: str) -> set[str]:
        cleaned = re.sub(r"[^\w\u0600-\u06FF]+", " ", text.lower())
        return {tok for tok in cleaned.split() if len(tok) >= 2}

    def _load_docs(self, db: Optional[Session]) -> list[dict]:
        if db is not None:
            rows = db.query(AgriculturalKnowledgeDocument).all()
            if rows:
                return [json.loads(r.content_json) for r in rows]
        with open(self.kb_path, "r", encoding="utf-8") as fh:
            return json.load(fh)

    def retrieve(self, query: str, db: Optional[Session] = None, top_k: int = 3) -> list[dict]:
        docs = self._load_docs(db)
        q_lower = query.lower()
        q_tokens = self._tokenize(query)
        scored: list[tuple[float, dict]] = []

        for doc in docs:
            score = 0.0
            for kw in doc.get("keywords", []):
                if kw.lower() in q_lower:
                    score += 3.8

            blob = " ".join(
                [
                    doc.get("title", ""),
                    doc.get("scientific_name", ""),
                    doc.get("definition", ""),
                    doc.get("causal_organism", ""),
                    " ".join(doc.get("symptoms", [])),
                    doc.get("favorable_conditions", ""),
                    " ".join(doc.get("prevention", [])),
                    doc.get("fr_summary", ""),
                    doc.get("ar_summary", ""),
                ]
            )
            doc_tokens = self._tokenize(blob)
            score += len(q_tokens & doc_tokens) * 0.85

            if score > 0:
                scored.append((round(score, 2), doc))

        scored.sort(key=lambda item: item[0], reverse=True)
        if not scored:
            fallback = [
                d for d in docs if d.get("doc_key") in ("kb-environmental-risk", "kb-safety-guardrails")
            ]
            return [{"score": 1.0, "doc": d} for d in fallback[:top_k]]

        return [{"score": s, "doc": d} for s, d in scored[:top_k]]

    @staticmethod
    def to_schemas(retrieved: list[dict]) -> list[RagSourceOut]:
        out: list[RagSourceOut] = []
        for item in retrieved:
            d = item["doc"]
            out.append(
                RagSourceOut(
                    doc_key=d["doc_key"],
                    title=d["title"],
                    source=d.get("source", "OliveShield Agronomy KB"),
                    publication_date=d.get("publication_date", "2024"),
                    disease_category=d.get("disease_category", "general"),
                    reference_url=d.get("reference_url", ""),
                    relevance_score=item["score"],
                )
            )
        return out
