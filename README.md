# StageTrack

StageTrack is an internship and PFE opportunity platform
connecting students, companies, and universities internationally.

## Project Structure

- backend/: Django REST Framework API
- frontend/: React application
- docs/: Project documentation and UML diagrams

## Backend Technologies

- Python
- Django
- Django REST Framework
- PostgreSQL

## Backend Setup

1. Navigate to the backend directory.
2. Create and activate a virtual environment.
3. Install requirements.
4. Configure your environment variables.
5. Run migrations.
6. Start the development server (`python manage.py runserver`).

## Frontend Technologies

- React 19 + Vite
- React Router
- Tailwind CSS (StageTrack Stitch design tokens)

## Frontend Setup

1. Navigate to `frontend/`.
2. Install dependencies: `npm install`.
3. Copy `.env.example` to `.env` if you need a custom API URL (by default Vite proxies `/api` to `http://127.0.0.1:8000`).
4. Start the development server: `npm run dev` (runs on `http://localhost:5173`).

## Project Status

Currently in development.