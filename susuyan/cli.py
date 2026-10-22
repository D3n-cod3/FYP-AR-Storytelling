"""Command-line commands: `flask --app susuyan seed` (and `demo`, added later)."""
import click
from flask import current_app

from .services.seed import load_content


def register_cli(app):
    @app.cli.command("seed")
    def seed_command():
        """Load or update the stories, terms, quizzes and badges from content/."""
        counts = load_content(current_app.config["CONTENT_DIR"])
        for kind, n in counts.items():
            click.echo(f"{kind}: {n}")

    @app.cli.command("demo")
    def demo_command():
        """Load the content, then create demo accounts with sample progress (safe to run twice)."""
        from .services.demo import create_demo_data

        load_content(current_app.config["CONTENT_DIR"])
        click.echo(create_demo_data())

    @app.cli.command("copy-data")
    def copy_data_command():
        """Copy everything from the local SQLite file (instance/susuyan.db) into the database in .env."""
        from sqlalchemy import create_engine

        from .config import LOCAL_SQLITE_URL
        from .extensions import db
        from .services.transfer import copy_database

        if db.engine.dialect.name == "sqlite":
            raise click.ClickException("SUSUYAN_DATABASE_URL is not set in .env, so there is nowhere to copy to.")
        counts = copy_database(create_engine(LOCAL_SQLITE_URL), db.engine)
        for table, n in counts.items():
            click.echo(f"{table}: {n}")
        click.echo(f"Copied {sum(counts.values())} rows to {db.engine.url.host}.")
