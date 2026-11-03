"""Entry point for Vercel, which looks for a Flask `app` in app.py.

Locally, keep using `flask --app susuyan run --debug` (see README.md).
"""
from susuyan import create_app

app = create_app()
