# StreakFlow ⚡
> A full-stack productivity tracker built with Django

![Python](https://img.shields.io/badge/Python-3.13-blue)
![Django](https://img.shields.io/badge/Django-6.0-green)
![Deployed](https://img.shields.io/badge/Deployed-Railway-purple)

## 🔗 Live Demo
👉 [web-production-da9c2.up.railway.app](https://web-production-da9c2.up.railway.app)

## 📸 Features
- ⚡ Daily task scheduling across 4 categories
- 🔥 Streak system with points & leveling
- 📊 Weekly activity chart
- 🎉 Animated dark-theme dashboard
- ⚡ Real-time updates without page reload (AJAX)

## 🛠️ Built With
- **Backend** — Django, Python, SQLite
- **Frontend** — HTML, CSS, JavaScript
- **Deployment** — Railway, GitHub

## 🚀 Run Locally
```bash
git clone https://github.com/Allendecodes/Streakflow.git
cd Streakflow
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

## 📁 Project Structure
```
streak_tracker/
├── tracker/          # Django app
│   ├── models.py     # Database models
│   ├── views.py      # Business logic
│   ├── urls.py       # URL routing
│   └── templates/    # HTML + CSS + JS
├── requirements.txt
└── Procfile          # Railway deployment
```git add README.md
