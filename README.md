# Ankio - English Learning Service Boilerplate

A modern full-stack boilerplate for the Ankio English learning service, featuring Next.js 16, FastAPI, and Convex for real-time synchronization.

## Installation

### Prerequisites
- Node.js 22+
- Python 3.13+
- pnpm (recommended) or npm
- uv or pip for Python packages

### Frontend Setup
```bash
cd frontend
pnpm install
# or
npm install
```

### Backend Setup
```bash
cd backend
uv pip install -r requirements.txt
# or
pip install -r requirements.txt
```

## Development

### Start Development Servers
Run all services concurrently:
```bash
npm run dev
```

This will start:
- Next.js frontend at http://localhost:3000
- FastAPI backend at http://localhost:8000
- Convex real-time database

### Individual Services
```bash
# Frontend only
cd frontend && pnpm dev

# Backend only
cd backend && uvicorn app.main:app --reload

# Convex only
npx convex dev
```

## Project Structure
```
ankio/
├── frontend/          # Next.js 16 application
├── backend/           # FastAPI backend
├── docs/              # Documentation
└── scripts/           # Development scripts
```

## Features
- ⚡ Next.js 16 with App Router
- 🚀 FastAPI with async support
- 🔄 Real-time sync with Convex
- 🎨 Tailwind CSS + shadcn/ui
- 🔒 JWT authentication
- 📱 Responsive design
- 🌍 Ready for Vercel & Koyeb deployment

## Testing
```bash
# Run all tests
npm test

# Frontend tests
cd frontend && pnpm test

# Backend tests
cd backend && pytest
```

## Deployment
- Frontend: Deploy to Vercel
- Backend: Deploy to Koyeb with Docker
- Database: Convex cloud

## License
MIT