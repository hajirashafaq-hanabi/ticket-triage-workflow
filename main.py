import sqlite3
from pathlib import Path
from typing import Literal
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel
import workflow

app = FastAPI(title="Ticket Triage Workflow")
STATIC_INDEX = Path(__file__).resolve().parent / "static" / "index.html"


class TicketRequest(BaseModel):
    subject: str
    body: str


class TicketStatusUpdate(BaseModel):
    status: Literal["triaged", "in_progress", "resolved", "closed"]


@app.on_event("startup")
def on_startup() -> None:
    workflow.init_db(workflow.DB_PATH)


@app.get("/", include_in_schema=False)
def serve_ui():
    return FileResponse(STATIC_INDEX)


@app.post("/triage")
def create_and_triage_ticket(req: TicketRequest):
    try:
        result = workflow.triage_ticket(req.subject, req.body)
        ticket_id = workflow.save_ticket(req.subject, req.body, result, db_path=workflow.DB_PATH)
        return {"id": ticket_id, **result.model_dump()}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/tickets")
def list_tickets():
    workflow.init_db(workflow.DB_PATH)
    with sqlite3.connect(workflow.DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute("SELECT * FROM tickets ORDER BY created_at DESC").fetchall()
        return [dict(row) for row in rows]


@app.patch("/tickets/{ticket_id}")
def update_ticket_status(ticket_id: int, payload: TicketStatusUpdate):
    workflow.init_db(workflow.DB_PATH)
    with sqlite3.connect(workflow.DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        cur = conn.execute(
            "UPDATE tickets SET status = ? WHERE id = ?",
            (payload.status, ticket_id),
        )
        if cur.rowcount == 0:
            raise HTTPException(status_code=404, detail="Ticket not found")
        row = conn.execute("SELECT * FROM tickets WHERE id = ?", (ticket_id,)).fetchone()
        return dict(row)
