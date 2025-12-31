import argparse
from pathlib import Path
import logging

from utils import input_non_empty

logger = logging.getLogger(__name__)

if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    )

    parser = argparse.ArgumentParser(
        description="Create folder structure for a project. Provide no arguments for interactive configuration."
    )
    parser.add_argument("--project-name", type=str, help="Project name")

    args = parser.parse_args()
    if args.project_name is None:
        args.project_name = input_non_empty("Enter project name: ")

    workdir = Path(f"projects/{args.project_name}")
    footage_path = workdir / "footage-raw"
    try:
        footage_path.mkdir(parents=True, exist_ok=False)
        logger.info(f"Created folder: {footage_path}")
    except FileExistsError:
        logger.warning(f"The following folder already exists: {footage_path}")
