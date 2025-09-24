import uvicorn
import uuid
from typing import Dict, List
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

# In-memory database to store chat sessions
# Keys are session IDs (strings), and values are lists of messages (strings).
chat_sessions: Dict[str, List[str]] = {}

# Pydantic model for the message in the request body
class Message(BaseModel):
    message: str

# Pydantic model for the session ID in the response
class SessionID(BaseModel):
    session_id: str

# Pydantic model for the list of messages in the response
class MessageList(BaseModel):
    messages: List[str]

app = FastAPI()

@app.post("/sessions/", response_model=SessionID, status_code=201)
def create_chat_session():
    """
    Create a new chat session and return its unique ID.
    """
    session_id = str(uuid.uuid4())
    chat_sessions[session_id] = []
    return {"session_id": session_id}

@app.post("/sessions/{session_id}/messages/", status_code=201)
def post_message_to_session(session_id: str, message: Message):
    """
    Post a new message to an existing chat session.
    """
    if session_id not in chat_sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    chat_sessions[session_id].append(message.message)
    return {"status": "Message posted successfully"}

@app.get("/sessions/{session_id}/messages/", response_model=MessageList)
def get_messages_from_session(session_id: str):
    """
    Get all messages from a specific chat session.
    """
    if session_id not in chat_sessions:
        raise HTTPException(status_code=404, detail="Session not found")
        
    return {"messages": chat_sessions[session_id]}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)