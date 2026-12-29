# StageTrack – Deployment Guide

## 1. Backend Deployment – Render

### Step 1: Prepare the Django Backend

1. Prepare the Django project for production.
2. Verify the dependencies listed in `requirements.txt`.
3. Ensure that the production configuration is ready.
4. Push the source code to the GitHub repository.

### Step 2: Create the Render Web Service

1. Log in to Render.
2. Create a new Web Service.
3. Connect the StageTrack GitHub repository.
4. Configure the backend root directory according to the project structure.
5. Select the Python environment.

### Step 3: Configure Deployment Commands

**Build Command:**

```bash
pip install -r requirements.txt && python manage.py collectstatic --noinput
```

**Start Command:**

```bash
gunicorn config.wsgi:application
```

These commands assume that the backend directory is configured as the Render root directory.

### Step 4: Create and Configure the PostgreSQL Database

1. Create a PostgreSQL database on Render.
2. Configure the database connection.
3. Provide the database credentials to the backend through environment variables.

### Step 5: Configure Backend Environment Variables

Configure the following variables in Render according to the Django project settings:

| Variable | Purpose |
|---|---|
| `SECRET_KEY` | Django secret key |
| `DEBUG` | Debug mode |
| `DATABASE_URL` | Database connection URL |
| `ALLOWED_HOSTS` | Allowed backend hostnames |
| `CORS_ALLOWED_ORIGINS` | Authorized frontend origins |
| `DJANGO_ENV` | Django environment |
| `RENDER` | Render environment indicator |
| `RENDER_EXTERNAL_HOSTNAME` | Render external hostname |
| `DB_NAME` | Database name, if used |
| `DB_USER` | Database username, if used |
| `DB_PASSWORD` | Database password, if used |
| `DB_HOST` | Database hostname, if used |
| `DB_PORT` | Database port, if used |

### Step 6: Configure CORS

Configure Django CORS settings to authorize the deployed Vercel frontend:

```text
https://stage-track-five.vercel.app
```

### Step 7: Deploy and Verify the Backend

1. Start the Render deployment.
2. Check the deployment logs.
3. Verify that the backend is accessible.
4. Check the Swagger API documentation.

**Backend URL:** https://stagetrack-backend.onrender.com

**Swagger UI:** https://stagetrack-backend.onrender.com/api/docs/

## 2. Frontend Deployment – Vercel

### Step 1: Prepare the React Frontend

1. Verify that the React application works locally.
2. Check the frontend dependencies and build configuration.
3. Push the source code to GitHub.

### Step 2: Create the Vercel Project

1. Log in to Vercel.
2. Import the StageTrack GitHub repository.
3. Configure the frontend root directory.
4. Configure the build settings for the Vite application.

### Step 3: Configure the Environment Variable

Add the following environment variable in Vercel:

```env
VITE_API_BASE_URL=https://stagetrack-backend.onrender.com/api/v1
```

This variable defines the backend API URL used by the React frontend.

### Step 4: Deploy the Frontend

1. Start the Vercel deployment.
2. Check the build logs.
3. Open the deployed application.
4. Verify communication between the frontend and backend.

**Frontend URL:** https://stage-track-five.vercel.app

## 3. Final Deployment Verification

After deploying the application, verify the following:

- Backend accessibility on Render.
- PostgreSQL database connection.
- Swagger API documentation availability.
- Frontend accessibility on Vercel.
- Communication between the frontend and backend.
- Correct operation of the main application features.

## 4. Deployment URLs

| Service | URL |
|---|---|
| Frontend | https://stage-track-five.vercel.app |
| Backend | https://stagetrack-backend.onrender.com |
| Swagger UI | https://stagetrack-backend.onrender.com/api/docs/ |
| OpenAPI Schema | https://stagetrack-backend.onrender.com/api/schema/ |