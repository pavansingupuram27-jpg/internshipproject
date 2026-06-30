# AI-Powered Chatbot

## Project Overview
This project is a complete AI-powered support chatbot built with a FastAPI backend, a polished vanilla JavaScript frontend, and a SQLite database for persistent conversations. It is designed as a beginner-friendly internship project with a production-ready structure and thoughtful comments.

## Features
- Intelligent FAQ support responses
- Optional Hugging Face transformer-based generation
- Conversation history stored in SQLite
- Modern chat UI with typing indicator and animations
- Dark mode toggle
- Export conversation as text
- Copy response button
- Input validation and friendly error handling

## Folder Structure
```text
AI-Chatbot/
├── backend/
│   ├── app.py
│   ├── chatbot.py
│   ├── database.py
│   ├── models.py
│   ├── requirements.txt
│   ├── chatbot.db
│   ├── .env
│   └── README.md
├── frontend/
│   ├── index.html
│   ├── style.css
│   ├── script.js
│   └── assets/
└── README.md
```

## Installation
```bash
cd AI-Chatbot/backend
python -m pip install -r requirements.txt
```

## How to Run
```bash
cd AI-Chatbot/backend
uvicorn app:app --host 0.0.0.0 --port 8000 --reload
```
Then open the frontend files in your browser, or serve them with a lightweight static server.

## API Documentation
FastAPI automatically provides Swagger documentation at:
- http://127.0.0.1:8000/docs

## Screenshots Placeholder
Screenshots can be added here after running the project locally.

## Future Enhancements
- Add user authentication
- Support multilingual conversations
- Integrate a larger domain-specific knowledge base
- Add message search and filtering
