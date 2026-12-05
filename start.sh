#!/bin/sh
set -e

# Create or update the database tables
flask db upgrade

# Load seed data only if the database is empty
python - <<'EOF'
from app import app
from app.models import Anime
from app.seeds import seed_users, seed_anime, seed_characters

with app.app_context():
    if Anime.query.count() == 0:
        seed_users()
        seed_anime()
        seed_characters()
EOF

exec gunicorn app:app
