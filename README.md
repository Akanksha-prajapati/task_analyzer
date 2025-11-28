# Smart Task Analyzer – Full Project (Version A)

## How to Run

### 1. Backend

```bash
cd backend
python -m venv venv
# Windows: venv\Scripts\activate
# Linux/Mac:
# source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Backend will be available at: `http://127.0.0.1:8000`

### 2. Frontend

Open `frontend/index.html` in your browser.

Make sure the backend is running before clicking **Analyze Tasks**.
