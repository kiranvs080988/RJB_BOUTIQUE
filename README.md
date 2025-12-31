# RJB Boutique Management System

A full-stack web application for managing boutique work orders, clients, and billing.

## Project Structure

```
RJB_BOUTIQUE/
├── frontend/          # React + TypeScript frontend
│   ├── src/
│   ├── public/
│   └── package.json
├── backend/           # FastAPI backend
│   ├── app/
│   ├── uploads/
│   └── requirements.txt
└── README.md
```

## Features

- **Client Management** - Store and manage customer information
- **Work Order Tracking** - Track orders from placement to delivery
- **Billing & Payments** - Manage payments, advances, and dues
- **Dashboard Analytics** - View business metrics and statistics
- **Status Management** - Track order progress through workflow stages
- **Image Uploads** - Attach photos to work orders
- **Search & Filter** - Find orders by date, status, or client

## Quick Start

### Prerequisites

- Python 3.8+
- Node.js 16+
- npm or yarn

### 1. Setup Backend

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Mac/Linux

# Install dependencies
pip install -r requirements.txt

# Run server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Backend will be available at http://localhost:8000

### 2. Setup Frontend

```bash
cd frontend

# Install dependencies
npm install

# Run development server
npm run dev
```

Frontend will be available at http://localhost:5173

## Tech Stack

### Frontend
- React 18 + TypeScript
- Vite
- Tailwind CSS
- shadcn/ui components
- TanStack Query
- React Router

### Backend
- FastAPI
- SQLAlchemy
- SQLite
- Pydantic
- Uvicorn

## API Documentation

Once the backend is running, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Development

See the README files in each directory for detailed information:
- [Frontend README](./frontend/README.md)
- [Backend README](./backend/README.md)

## License

MIT
