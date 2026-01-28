from sqlalchemy import text

from app import create_app, db


def main() -> None:
    app = create_app()
    print("SQLALCHEMY_DATABASE_URI =", app.config.get("SQLALCHEMY_DATABASE_URI"))

    with app.app_context():
        version = db.session.execute(text("select version()")).scalar()
        ident = db.session.execute(text("select current_database(), current_user")).first()

    print("version() =", version)
    print("(current_database, current_user) =", ident)


if __name__ == "__main__":
    main()

