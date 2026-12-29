from contextlib import asynccontextmanager
from pathlib import Path
import sqlite3
from typing import Literal

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel

import workflow


@asynccontextmanager
async def lifespan(app: FastAPI):
    workflow.init_db()
    yield


app = FastAPI(lifespan=lifespan)


class TicketRequest(BaseModel):
    subject: str
    body: str


class TicketStatusUpdate(BaseModel):
    status: Literal["open", "in_progress", "resolved"]


@app.get("/")
def serve_ui():
    return FileResponse(Path(__file__).resolve().parent / "index.html")


@app.post("/triage")
def create_and_triage_ticket(req: TicketRequest):
    try:
        result = workflow.triage_ticket(req.subject, req.body)
        ticket_id = workflow.save_ticket(req.subject, req.body, result)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    return {"id": ticket_id, **result.model_dump()}


@app.get("/tickets")
def list_tickets():
    # Keep your existing DB query / response shape here
    ...


@app.patch("/tickets/{ticket_id}")
def update_ticket_status(ticket_id: int, payload: TicketStatusUpdate):
    # Keep your existing update logic / 404 check here
    ...
