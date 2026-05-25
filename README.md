# DocForge AI — Agentic AI Document Review System

An intelligent document generation system using multi-agent AI pipeline.

## Project Overview
- Writer Agent generates structured PRD documents
- Critic Agent scores and reviews the document
- Auto revision loop if score is below threshold
- Human-in-the-Loop approval before finalizing

## Tech Stack
- Backend: Python, FastAPI
- AI: Ollama (phi3 - local LLM, no API key needed)
- Agent Pipeline: LangChain
- Frontend: HTML, CSS, JavaScript

## Project Structure
Agentic_AI_Document_ReviewSystem/
├── agents/graph.py     — AI agent pipeline
├── api/main.py         — FastAPI backend
├── app/llm.py          — LLM configuration
├── app/models.py       — Data models
├── app/prompts.py      — Agent prompts
├── app/store.py        — Task storage
├── frontend.html       — Web interface
└── test_api.py         — API testing

## How to Run
1. Install Ollama and pull phi3 model
2. Install dependencies: pip install -r requirements.txt
3. Start server: uvicorn api.main:app --reload
4. Open frontend.html in browser

## API Endpoints
- POST /generate — Start document generation
- GET  /status/{task_id} — Check progress
- POST /approve/{task_id} — Human approval
