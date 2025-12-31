import argparse
from pathlib import Path

from utils import input_non_empty

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Create folder structure for project. Provide no arguments for interactive configuration."
    )
    parser.add_argument("--project-name", type=str, help="Project name")

    args = parser.parse_args()
    if args.project_name is None:
        args.project_name = input_non_empty("Enter project name: ")

    workdir = Path(f"projects/{args.project_name}")
    footage_path = workdir / "footage-raw"
    try:
        footage_path.mkdir(parents=True, exist_ok=False)
        print(f"Created folder: {footage_path}")
    except FileExistsError:
        print(f"Following folder already exists: {footage_path}")
