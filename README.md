
# FastAPI Starter Template

A reusable Python FastAPI backend starter template.

## Features

- FastAPI application structure
- PostgreSQL database integration
- SQLAlchemy ORM
- User registration
- Secure password hashing using Argon2
- JWT authentication
- Protected API endpoints
- Pydantic request and response validation
- Environment-based configuration
- Swagger API documentation

## Technology Stack

- Python 3.14
- FastAPI
- PostgreSQL
- SQLAlchemy
- PyJWT
- Pydantic
- Argon2

## Setup Instructions

### 1. Clone the repository

git clone YOUR_REPOSITORY_URL

cd fastapi-starter-template

### 2. Create virtual environment

python3 -m venv .venv

### 3. Activate virtual environment

source .venv/bin/activate

### 4. Install dependencies

python -m pip install -r requirements.txt

### 5. Configure environment

cp .env.example .env

Update DATABASE_URL and SECRET_KEY in .env.

### 6. Create PostgreSQL database

CREATE DATABASE your_database_name;

### 7. Create database tables

python create_tables.py

### 8. Run application

python -m uvicorn app.main:app --reload

## API Documentation

http://127.0.0.1:8000/docs

## Available APIs

| Method | Endpoint | Description |
|---|---|---|
| GET | / | Application status |
| GET | /health | Health check |
| POST | POST /api/v1/auth/register | User registration |
| POST | /api/v1/auth/login | User login |
| GET | /api/v1/auth/me | Current user profile |
