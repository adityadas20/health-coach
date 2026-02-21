# Mini AI Health Coach

A FastAPI-based backend for a chat-driven AI health assistant.

## Tech Stack
- FastAPI
- PostgreSQL
- SQLAlchemy
- Google Gemini 2.5 Flash

## Features Implemented

- Persistent chat history
- Sliding context window (last 12 messages)
- Long-term user profile memory
- Protocol-based instruction injection
- LLM integration
- Pagination endpoint for chat history

## Architecture Overview

The backend is structured into:
- Routing layer (FastAPI endpoints)
- Service layer (chat orchestration)
- LLM service abstraction
- Protocol matching engine
- Database models

When a message is received:
1. Message is persisted.
2. Last 12 messages are retrieved.
3. User profile summary is injected.
4. Protocol guidance is injected if matched.
5. Composite prompt is sent to Gemini.
6. Assistant response is persisted and returned.

## Context Handling

A sliding window approach is used to prevent context overflow.  
In production, token-based trimming and rolling summarization would be implemented.

## Running Locally

1. Clone repository
2. Create virtual environment
3. Install dependencies:
   pip install -r requirements.txt
4. Create `.env` file:

DATABASE_URL=postgresql://<user>:<password>@localhost:5432/disha_db  
GEMINI_API_KEY=your_key_here

5. Run:
   uvicorn main:app --reload