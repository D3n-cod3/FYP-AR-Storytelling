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
