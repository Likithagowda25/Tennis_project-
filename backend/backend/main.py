from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from integrated_chatbot import answer_question


app = FastAPI(
    title="Tennis Chatbot API",
    version="1.0.0"
)

# Allow frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # later restrict in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Request schema
class ChatRequest(BaseModel):
    question: str


# Health check endpoint
@app.get("/")
def health_check():
    return {
        "status": "running",
        "message": "Tennis Chatbot API is running"
    }


# Chat endpoint
@app.post("/chat")
def chat(request: ChatRequest):

    response = answer_question(request.question)

    print("LLM RESPONSE:",response)

    return response

# uvicorn main:app --reload