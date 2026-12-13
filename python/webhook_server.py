"""Verify HotAPI webhooks, store each event once, then acknowledge.

Run: uvicorn webhook_server:app --port 8000
"""

from __future__ import annotations

import os
import sqlite3
from contextlib import closing

from fastapi import FastAPI, HTTPException, Request
from hotapi import WebhookSignatureError, parse_webhook_event

SECRET = os.environ["HOTAPI_WEBHOOK_SECRET"]  # whsec_... from Dashboard > Webhooks
DB_PATH = os.environ.get("WEBHOOK_DB", "webhook_events.db")

app = FastAPI()

with closing(sqlite3.connect(DB_PATH)) as db, db:
    db.execute("CREATE TABLE IF NOT EXISTS events (id TEXT PRIMARY KEY, body BLOB NOT NULL)")


@app.post("/hooks/hotapi")
async def receive(request: Request) -> dict[str, bool]:
    # Verify the raw bytes. Parsing and re-serializing JSON breaks the signature.
    raw_body = await request.body()
    try:
        event = parse_webhook_event(raw_body, request.headers, SECRET)
    except WebhookSignatureError as err:
        raise HTTPException(status_code=401, detail="invalid signature") from err

    # Deliveries can repeat. The primary key stores each event once, and a repeat
    # still gets a 2xx so that HotAPI stops retrying.
    event_id = event.id or f"{event.data.id}:{event.event}"
    with closing(sqlite3.connect(DB_PATH)) as db, db:
        is_new = db.execute(
            "INSERT OR IGNORE INTO events (id, body) VALUES (?, ?)", (event_id, raw_body)
        ).rowcount
    print(f"{event.event} {event.data.id} {'stored' if is_new else 'duplicate'}", flush=True)

    # Reply within 10 seconds. Process stored events in a separate worker.
    return {"ok": True}
