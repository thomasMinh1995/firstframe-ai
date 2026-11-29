"""Assign a known owner to one legacy project in an explicit SQLite file."""

import argparse
from pathlib import Path

from app.application.project_store import ProjectConflict, ProjectStore


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", type=Path, required=True)
    parser.add_argument("--project", required=True)
    parser.add_argument("--uid", required=True)
    args = parser.parse_args()
    if not args.database.is_file():
        parser.error("Database does not exist.")
    try:
        ProjectStore(args.database).assign_legacy_owner(args.project, args.uid)
    except (ProjectConflict, ValueError) as error:
        parser.error(str(error))
    print("Owner assigned. Project content and revision were preserved.")


if __name__ == "__main__":
    main()
