import click
from flask.cli import with_appcontext

from .extensions import db
from .models import User


@click.command("create-user")
@click.argument("email")
@click.argument("password")
@with_appcontext
def create_user(email: str, password: str):
    user = User(email=email)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    click.echo(f"Created user {email}")


def register_cli(app):
    app.cli.add_command(create_user)

