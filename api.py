from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from uuid import uuid4

from main import create_chat
from google.genai.errors import ServerError

app = FastAPI(title="RestaurantOps AI")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
sessions = {}
class ChatRequest(BaseModel):
    message: str
    session_id: str | None = None


@app.post("/chat")
def chat_endpoint(request: ChatRequest):

    session_id = request.session_id

    if not session_id or session_id not in sessions:

        session_id = str(uuid4())

        client, chat = create_chat()

        sessions[session_id] = {
            "client": client,
            "chat": chat
        }

    chat = sessions[session_id]["chat"]

    try:
        response = chat.send_message(request.message)

        return {
            "session_id": session_id,
            "response": response.text
        }

    except ServerError as error:

        if error.code == 503:
            raise HTTPException(
                status_code=503,
                detail="Gemini is temporarily unavailable. Try again later."
            )

        raise HTTPException(
            status_code=500,
            detail="Gemini request failed."
        )
