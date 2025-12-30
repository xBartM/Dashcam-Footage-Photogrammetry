import argparse
from pathlib import Path

# from pathlib import Path
from utils import input_non_empty

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Create folder structure for project. Provide no arguments for interactive configuration."
    )
    parser.add_argument("--start_pos", type=str, help="Starting position")
    parser.add_argument("--end_pos", type=str, help="Ending position")

    args = parser.parse_args()

    # Prompt for missing args:
    if args.start_pos is None:
        args.start_pos = input_non_empty("Enter starting position: ")

    if args.end_pos is None:
        args.end_pos = input_non_empty("Enter ending position: ")

    base_path = Path(f"projects/{args.start_pos}-{args.end_pos}/footage-raw")
    base_path.mkdir(parents=True, exist_ok=True)
    print(f"Created folder: {base_path}")
