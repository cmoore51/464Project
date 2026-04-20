# News Portal (Flask + MySQL)

Basic news website that reads stories from MySQL and renders them in cards/pages.

## Requirements

- Python 3.9+
- MySQL (or MAMP MySQL)
- Packages in `requirements.txt`

## Quick Start

1. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Create and seed the database:
   ```bash
   mysql -u root -proot < init.sql
   or run
   python -c "from db import populate_db; populate_db()"
   ```
3. Start the app:
   ```bash
   python3 app.py
   ```
4. Open:
   - `http://127.0.0.1:5000/`
   - `http://127.0.0.1:5000/news`

## Database Config

Connection settings are in `db.py`:
- host: `127.0.0.1`
- port: `3306`
- user: `root`
- password: `root`
- database: `news_portal`

If your MySQL port or credentials are different (for example MAMP), update `DB_CONFIG` in `db.py`.

## Routes

- `/` Home page
- `/news` News list (supports `?category=Technology` etc.)
- `/story/<id>` Story detail page
- `/api/stories` Stories JSON
- `/api/stories/<id>` Single story JSON
