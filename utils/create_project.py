import argparse
from pathlib import Path
from pathvalidate import sanitize_filename


def create_project_folders(start_pos, end_pos, num_cameras, num_rides):
    """
    Create a folder structure under projects/{start_pos}-{end_pos}/footage-raw.

    For each ride and camera, a folder is created:
    projects/{start_pos}-{end_pos}/footage-raw/ride{ride_num}/cam{cam_num}

    Args:
        start_pos (str): Starting position name.
        end_pos (str): Ending position name.
        num_cameras (int): Number of cameras.
        num_rides (int): Number of rides.
    """
    base_path = Path(f"projects/{start_pos}-{end_pos}/footage-raw")

    for ride_num in range(num_rides):
        for cam_num in range(num_cameras):
            folder_path = base_path / f"ride{ride_num}" / f"cam{cam_num}"
            folder_path.mkdir(parents=True, exist_ok=True)
            print(f"Created folder: {folder_path}")


def input_int_positive(prompt):
    """
    Prompt the user repeatedly until they enter a valid positive integer.

    Args:
        prompt (str): The input prompt message to display to the user.

    Returns:
        int: A positive integer entered by the user.
    """
    while True:
        try:
            result = int(input(prompt))
            if result > 0:
                return result
            else:
                raise ValueError
        except ValueError:
            print("Please enter a valid integer greater than 0.")


def input_choice(prompt, default=False):
    """
    Prompt the user to enter 'y' or 'n', with validation and a default choice.

    Args:
        prompt (str): The prompt message shown to the user.
        default (bool): The default choice if the user inputs nothing
            (True for 'Y', False for 'N').

    Returns:
        bool: True (for 'y') or False (for 'n') representing the user's choice.
    """
    prompt_full = f"{prompt} [{'Y' if default else 'y'}/{'n' if default else 'N'}]: "

    while True:
        choice = input(prompt_full).strip()
        if not choice:
            return default
        elif choice.lower() == "y":
            return True
        elif choice.lower() == "n":
            return False
        else:
            print("Please enter 'y' or 'n'.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Create folder structure for footage. Provide no arguments for interactive configuration."
    )
    parser.add_argument("--start_pos", type=str, help="Starting position")
    parser.add_argument("--end_pos", type=str, help="Ending position")
    parser.add_argument("--num_cameras", type=int, help="Number of cameras")
    parser.add_argument("--num_rides", type=int, help="Number of rides")

    args = parser.parse_args()

    # Prompt for missing args:
    if args.start_pos is None:
        args.start_pos = input("Enter starting position: ")

    if args.end_pos is None:
        args.end_pos = input("Enter ending position: ")

    camera_aliases = {}
    if args.num_cameras is None:
        args.num_cameras = input_int_positive("Enter number of cameras: ")
        if input_choice("Define custom camera aliases?"):
            camera_aliases = {
                f"cam{i}": sanitize_filename(input(f"Camera {i} name: "))
                for i in range(args.num_cameras)
            }

    ride_aliases = {}
    if args.num_rides is None:
        args.num_rides = input_int_positive("Enter number of rides: ")
        if input_choice("Define custom ride aliases?"):
            ride_aliases = {
                f"ride{i}": sanitize_filename(input(f"Ride {i} name: "))
                for i in range(args.num_rides)
            }

    create_project_folders(
        args.start_pos, args.end_pos, args.num_cameras, args.num_rides
    )
