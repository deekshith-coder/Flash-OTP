"""
database.py
------------
Holds the single shared SQLAlchemy instance used across the app.
Kept in its own module (separate from models.py and app.py) to avoid
circular imports: models.py imports `db` from here, and app.py
initializes it against the Flask app.
"""

from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()
