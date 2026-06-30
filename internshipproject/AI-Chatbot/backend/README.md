# Backend README

## Overview
This backend powers an AI-driven customer support chatbot built with FastAPI, SQLAlchemy, and Hugging Face Transformers.

## Features
- REST API endpoints for chat and history
- SQLite persistence with SQLAlchemy ORM
- FAQ handling for common support questions
- Optional Hugging Face conversational model support
- CORS enabled for frontend integration

## Installation
```bash
cd backend
python -m pip install -r requirements.txt
```

## Run the server
```bash
uvicorn app:app --host 0.0.0.0 --port 8000 --reload
```

## API Endpoints
- POST /chat
- GET /history
- DELETE /history
- GET /health
