# RJB Boutique - Backend

FastAPI backend for the RJB Boutique Management System.

## Tech Stack

- **Framework**: FastAPI
- **Database**: SQLite with SQLAlchemy ORM
- **Validation**: Pydantic
- **Server**: Uvicorn

## Setup

1. **Create virtual environment** (recommended):
```bash
python -m venv venv
source venv/bin/activate  # On Mac/Linux
# or
venv\Scripts\activate  # On Windows
```

2. **Install dependencies**:
```bash
pip install -r requirements.txt
```

## Running the Server

From the `backend` directory:

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at:
- **API Server**: http://localhost:8000
- **API Docs (Swagger)**: http://localhost:8000/docs
- **API Docs (ReDoc)**: http://localhost:8000/redoc

## Project Structure

```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py           # FastAPI app entry point
│   ├── database.py       # Database configuration
│   ├── models.py         # SQLAlchemy models
│   ├── schemas.py        # Pydantic schemas
│   ├── crud.py           # Database operations
│   └── routers/          # API endpoints
│       ├── work_orders.py
│       ├── clients.py
│       ├── dashboard.py
│       ├── admin.py
│       ├── status.py
│       └── search.py
├── uploads/              # Image storage
├── boutique_orders_v2.db # SQLite database
└── requirements.txt      # Python dependencies
```

## API Features

- Client management
- Work order CRUD operations
- Dashboard analytics
- Payment tracking
- Image upload/download
- Status management
- Search and filtering
