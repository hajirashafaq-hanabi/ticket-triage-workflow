import os
import sqlite3
import time
from pathlib import Path
from typing import Literal
from google import genai
from google.genai import types
from google.genai.errors import ServerError
from pydantic import BaseModel

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "tickets.db"
SCHEMA_PATH = BASE_DIR / "schema.sql"


class TriageResult(BaseModel):
    category: Literal["billing", "technical", "account", "general"]
    priority: Literal["low", "medium", "high", "urgent"]
    summary: str
    suggested_reply: str


def init_db(db_path: Path | None = None) -> None:
    target_db = db_path or DB_PATH
    with sqlite3.connect(target_db) as conn:
        conn.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))


def triage_ticket(subject: str, body: str) -> TriageResult:
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("Set the GEMINI_API_KEY environment variable first.")

    client = genai.Client(api_key=api_key)
    prompt = f"""Triage the following customer support ticket.
Subject: {subject}
Body: {body}
"""
    last_err = None
    for attempt in range(3):
        try:
            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=TriageResult,
                ),
            )
            return TriageResult.model_validate_json(response.text)
        except ServerError as e:
            last_err = e
            if e.code == 503 and attempt < 2:
                time.sleep(2 * (attempt + 1))
                continue
            raise
    raise last_err


def save_ticket(subject: str, body: str, result: TriageResult, db_path: Path | None = None) -> int:
    target_db = db_path or DB_PATH
    init_db(target_db)
    with sqlite3.connect(target_db) as conn:
        cursor = conn.execute(
            """
            INSERT INTO tickets (subject, body, category, priority, summary, suggested_reply)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                subject,
                body,
                result.category,
                result.priority,
                result.summary,
                result.suggested_reply,
            ),
        )
        return cursor.lastrowid
