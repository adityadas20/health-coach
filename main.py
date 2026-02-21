from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from db import SessionLocal, engine
from models import Base, User
from chat_service import handle_chat, get_user_messages

app = FastAPI()

Base.metadata.create_all(bind=engine)

@app.get("/")
def root():
    return {"status": "running"}


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.post("/chat")
def chat(message: dict, db: Session = Depends(get_db)):
    text = message.get("message")

    if not text or len(text) > 1500:
        raise HTTPException(status_code=400, detail="Invalid message")

    # NOTE: For now assuming single user
    user = db.query(User).first()
    if not user:
        user = User()
        db.add(user)
        db.commit()
        db.refresh(user)

    reply = handle_chat(db, user.id, text)

    return {"reply": reply}

@app.get("/messages")
def get_messages(limit: int = 20, db: Session = Depends(get_db)):
    user = db.query(User).first()
    if not user:
        return []
    
    messages = get_user_messages(db, user.id, limit)
    
    return [
        {
            "content": m.content,
            "is_from_user": m.is_from_user,
            "created_at": m.created_at
        }
        for m in messages
    ]