from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from app.db import init_db, get_session
from app.models import Conversation, Message, PromptCache
from app.dlp import scan_text
from app.router import select_model_deterministic
from sqlmodel import Session

app = FastAPI(title="PromptShield - MVP Backend")

# allow frontend dev server
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def on_startup():
    init_db()

@app.post("/scan")
def scan(payload: dict):
    text = payload.get("text", "")
    return scan_text(text)

@app.post("/conversations")
def create_convo(payload: dict, session: Session = Depends(get_session)):
    owner = payload.get("owner")
    convo = Conversation(owner_user=owner)
    session.add(convo); session.commit(); session.refresh(convo)
    return {"convo_id": convo.id}

@app.post("/conversations/{convo_id}/messages")
def post_message(convo_id: str, payload: dict, session: Session = Depends(get_session)):
    content = payload.get("content", "")
    s = scan_text(content)
    if s["risky"]:
        # Block and return details for demo (in real app, you may redact instead)
        raise HTTPException(status_code=400, detail={"risky": True, "tags": s["tags"]})

    canonical = s["canonical"]
    hashv = s["prompt_hash"]

    pc = session.get(PromptCache, hashv)
    if not pc:
        sel = select_model_deterministic(canonical)
        pc = PromptCache(
            prompt_hash=hashv,
            canonical_prompt=canonical,
            assigned_model_id=sel["model_id"],
            router_version="v1",
        )
        session.add(pc); session.commit()

    convo = session.get(Conversation, convo_id)
    if not convo:
        raise HTTPException(status_code=404, detail="Conversation not found")

    if not convo.assigned_model_id:
        convo.assigned_model_id = pc.assigned_model_id
        convo.router_version = pc.router_version
        session.add(convo); session.commit()

    # store user message
    um = Message(convo_id=convo_id, role="user", content=content)
    session.add(um); session.commit()

    # mock assistant reply for MVP
    reply_text = f"[mock reply from {convo.assigned_model_id}] received your prompt"
    am = Message(convo_id=convo_id, role="assistant", content=reply_text)
    session.add(am); session.commit()

    return {"reply": reply_text, "model_used": convo.assigned_model_id}
