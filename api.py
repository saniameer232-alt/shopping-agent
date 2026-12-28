from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from src.agent import ShoppingAgent

app = FastAPI(
    title="Shopping Agent API",
    description="Conversational AI Shopping Agent",
    version="1.0.0"
)

class ChatRequest(BaseModel):
    message: str
    session_id: str = "default"

agents = {}

@app.get("/")
def home():
    return {"message": "Shopping Agent API is running"}

@app.get("/health")
def health():
    return {"status": "healthy"}

@app.post("/chat")
def chat(request: ChatRequest):
    try:
        if request.session_id not in agents:
            agents[request.session_id] = ShoppingAgent()

        reply = agents[request.session_id].chat(request.message)

        return {
            "session_id": request.session_id,
            "reply": reply
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
