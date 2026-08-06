import sys
import subprocess
import uvicorn

from app.config import settings


def run_migration(message: str):
    subprocess.run(
        [
            "alembic",
            "revision",
            "--autogenerate",
            "-m",
            message,
        ],
        check=True,
    )


def upgrade_database():
    subprocess.run(
        ["alembic", "upgrade", "head"],
        check=True,
    )


if __name__ == "__main__":

    command = sys.argv[1] if len(sys.argv) > 1 else "server"

    if command == "migration":
        message = (
            sys.argv[2]
            if len(sys.argv) > 2
            else "auto migration"
        )

        run_migration(message)

    elif command == "upgrade":
        upgrade_database()

    else:
        uvicorn.run(
            "app.main:app",
            host="127.0.0.1",
            port=settings.PORT,
            reload=True,
        )