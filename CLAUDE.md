# NutriScan

Personalized nutrition mobile app: barcode scanning, pantry tracking, AI diet planning.

## Stack
- Backend: Django REST Framework (D:\nutriscan\backend)
- Frontend: Ionic 8 + Angular (D:\nutriscan\frontend)
- AI: Ollama (llama3.2) for meal plan generation
- APIs: OpenFoodFacts for product data

## Running locally

### Backend
```
cd D:\nutriscan\backend
.venv\Scripts\python manage.py runserver 8000
```

### Frontend
```
cd D:\nutriscan\frontend
npx ionic serve
```

## Key decisions
- Allergen and dietary restriction checks are hard-coded safety rules, never delegated to AI
- Session-based auth with CSRF tokens (not JWT)
- SQLite for dev, PostgreSQL for prod (Render)
- uv for Python dependency management (uses D:\life-dashboard\.tools\uv\uv.exe)
