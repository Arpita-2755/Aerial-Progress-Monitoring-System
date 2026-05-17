# Deployment Guide

## Local

Run the backend and frontend in two terminals:

```powershell
cd backend
python run.py
```

```powershell
cd frontend
npm run dev
```

## Render

`render.yaml` contains a two-service deployment blueprint. Set `FRONTEND_ORIGIN` to the deployed frontend URL and set `VITE_API_URL` to the backend URL. For production, use a managed PostgreSQL database or persistent disk because SQLite is best suited to demos and small deployments.

## Environment Variables

- `SECRET_KEY`
- `DATABASE_URL`
- `FRONTEND_ORIGIN`
- `ENABLE_YOLO`
- `YOLO_MODEL_PATH`
- `MAX_CONTENT_LENGTH_MB`
