# NutriScan — Implementation Plan

Personalized nutrition mobile app: barcode scanning, pantry tracking, AI diet planning.

## Stack

- **Backend:** Django REST Framework + SQLite (dev) / PostgreSQL (prod)
- **Frontend:** Ionic 8 + Angular 19 (PWA, Capacitor-ready)
- **AI:** Ollama (llama3.2 or similar) for meal planning
- **APIs:** OpenFoodFacts (product data + barcode), USDA FoodData Central (nutrition)
- **Hosting:** Render (Django web service)

## Project Structure

```
D:\nutriscan\
├── backend/              # Django project
│   ├── nutriscan/        # Django settings
│   ├── accounts/         # User auth + health profile
│   ├── products/         # Product lookup, barcode, nutrition
│   ├── pantry/           # Pantry items + expiry tracking
│   ├── planner/          # AI meal planning + grocery gaps
│   └── dashboard/        # Nutrition tracking + analytics
├── frontend/             # Ionic/Angular app
│   └── src/app/
│       ├── pages/        # scanner, pantry, profile, planner, dashboard
│       ├── services/     # API service, auth, scanner
│       └── components/   # shared UI components
└── docs/
```

## Backend Models

### accounts
- **UserProfile**: user FK, age, gender, height_cm, weight_kg, activity_level, goal (lose/gain/maintain)
- **Allergy**: user FK, allergen (peanuts, gluten, dairy, etc.)
- **DietaryRestriction**: user FK, restriction (vegan, keto, diabetic, halal, etc.)

### products
- **Product**: barcode, name, brand, image_url, serving_size, calories, protein, carbs, fat, fiber, sugar, sodium, allergens (JSON), source (openfoodfacts/usda), raw_data (JSON)

### pantry
- **PantryItem**: user FK, product FK (nullable), custom_name, category (produce/dairy/grain/protein/etc), quantity, unit, expiry_date, added_date

### planner
- **MealPlan**: user FK, week_start, created_at
- **MealPlanDay**: plan FK, day (0-6), breakfast/lunch/dinner/snacks (JSON each)
- **GroceryItem**: plan FK, name, quantity, unit, category, is_purchased

### dashboard
- **NutritionLog**: user FK, date, meal_type, food_name, calories, protein, carbs, fat, fiber

## API Endpoints

```
POST   /api/auth/register/
POST   /api/auth/login/
POST   /api/auth/logout/

GET/PUT /api/profile/
GET/POST/DELETE /api/profile/allergies/
GET/POST/DELETE /api/profile/restrictions/
GET    /api/profile/bmi/

GET    /api/products/scan/{barcode}/     # lookup + verdict
GET    /api/products/search/?q=          # text search
POST   /api/products/verdict/{id}/       # personal verdict based on profile

GET/POST /api/pantry/
PUT/DELETE /api/pantry/{id}/
GET    /api/pantry/expiring/             # items expiring within 3 days
GET    /api/pantry/categories/

POST   /api/planner/generate/           # AI generates meal plan
GET    /api/planner/plans/
GET    /api/planner/plans/{id}/
GET    /api/planner/plans/{id}/grocery-list/
PUT    /api/planner/grocery/{id}/toggle/ # mark purchased

GET    /api/dashboard/today/
GET    /api/dashboard/week/
POST   /api/dashboard/log/
GET    /api/dashboard/targets/           # personalized daily targets
```

## Frontend Pages

1. **Login/Register** — simple email+password auth
2. **Scanner** — camera barcode scan → product card with verdict
3. **Pantry** — list with categories, add/edit/delete, expiry alerts
4. **Profile** — health info, allergies, restrictions, goals, BMI
5. **Planner** — generate meal plan, view by day, grocery list
6. **Dashboard** — daily/weekly nutrition charts, intake logging

## Safety Rules (Hard-coded, not AI)

- Allergen check: compare product allergens against user allergies → WARNING
- Restriction check: e.g., dairy product + lactose intolerant → WARNING
- Diabetic: flag high-sugar items (>15g per serving)
- Keto: flag high-carb items (>10g per serving)
- These run server-side before any AI analysis

## Ollama Integration

- Model: llama3.2 (or mistral as fallback)
- Prompt template: user profile + pantry items + goals → structured meal plan JSON
- Fallback: if Ollama unavailable, return error message (not crash)
- Dev: localhost:11434, Prod: hosted Ollama or fallback endpoint

## Deployment (Render)

- Django web service with gunicorn
- Static files via whitenoise
- SQLite for dev, PostgreSQL for prod (separate from life-dashboard's DB)
- Environment variables for secrets, Ollama URL, DB URL
