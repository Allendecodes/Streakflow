#!/bin/bash
# StreakFlow Setup & Run Script
echo "⚡ Setting up StreakFlow..."

cd "$(dirname "$0")"

# Install Django if needed
pip install django --break-system-packages -q

# Run migrations
python manage.py makemigrations tracker --settings=streak_tracker.settings
python manage.py migrate --settings=streak_tracker.settings

# Create superuser non-interactively
echo "from django.contrib.auth import get_user_model; U=get_user_model(); U.objects.filter(username='admin').exists() or U.objects.create_superuser('admin','admin@streakflow.com','admin123')" | python manage.py shell --settings=streak_tracker.settings

echo ""
echo "✅ StreakFlow is ready!"
echo "🚀 Starting server at http://127.0.0.1:8000"
echo "🔑 Admin panel: http://127.0.0.1:8000/admin (user: admin / pass: admin123)"
echo ""
python manage.py runserver --settings=streak_tracker.settings
