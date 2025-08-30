import argparse
from typing import Mapping
# from pathlib import Path
from utils import input_non_empty, input_int_positive, make_base_path
# from utils.py import input_choice


def create_project_folders(
    start_pos: str,
    end_pos: str,
    num_cameras: int,
    num_rides: int,
    cam_aliases: Mapping[str, str] | None = None,
    ride_aliases: Mapping[str, str] | None = None,
) -> None:
    """
    Create a folder structure under projects/{start_pos}-{end_pos}/footage-raw.

    For each ride and camera, a folder is created:
        {ride_folder}/{camera_folder}

    where:
        - ride_folder is either ride_aliases["ride{ride_num}"] if provided,
          otherwise the default "ride{ride_num}".
        - camera_folder is either cam_aliases["cam{cam_num}"] if provided,
          otherwise the default "cam{cam_num}".

    Args:
        start_pos (str): Starting position name.
        end_pos (str): Ending position name.
        num_cameras (int): Number of cameras.
        num_rides (int): Number of rides.
        cam_aliases (dict[str, str] | None): Optional dictionary mapping
            camera keys ('cam0', 'cam1', etc.) to alias strings for folder names.
            If None or key not found, defaults to 'cam{cam_num}'.
        ride_aliases (dict[str, str] | None): Optional dictionary mapping
            ride keys ('ride0', 'ride1', etc.) to alias strings for folder names.
            If None or key not found, defaults to 'ride{ride_num}'.

    Returns:
        None: Creates the directories on the filesystem.
    """
    if not ride_aliases:
        ride_aliases = {}
    if not cam_aliases:
        cam_aliases = {}

    # base_path = Path(f"projects/{start_pos}-{end_pos}/footage-raw")
    base_path = make_base_path(f"{start_pos}-{end_pos}") / "footage-raw"

    for ride_num in range(num_rides):
        for cam_num in range(num_cameras):
            ride_alias = ride_aliases.get(f"ride{ride_num}", "")
            ride_alias = ride_alias if ride_alias else f"ride{ride_num}"
            cam_alias = cam_aliases.get(f"cam{cam_num}", "")
            cam_alias = cam_alias if cam_alias else f"cam{cam_num}"
            folder_path = base_path / ride_alias / cam_alias
            folder_path.mkdir(parents=True, exist_ok=True)
            print(f"Created folder: {folder_path}")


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
        args.start_pos = input_non_empty("Enter starting position: ")

    if args.end_pos is None:
        args.end_pos = input_non_empty("Enter ending position: ")

    camera_aliases = {}
    if args.num_cameras is None:
        args.num_cameras = input_int_positive("Enter number of cameras: ")
        # if input_choice("Define custom camera aliases?"):
        #     camera_aliases = {
        #         f"cam{i}": sanitize_filename(input(f"Camera {i} name: [cam{i}] "))
        #         for i in range(args.num_cameras)
        #     }

    ride_aliases = {}
    if args.num_rides is None:
        args.num_rides = input_int_positive("Enter number of rides: ")
        # if input_choice("Define custom ride aliases?"):
        #     ride_aliases = {
        #         f"ride{i}": sanitize_filename(input(f"Ride {i} name: [ride{i}] "))
        #         for i in range(args.num_rides)
        #     }

    create_project_folders(
        args.start_pos,
        args.end_pos,
        args.num_cameras,
        args.num_rides,
        # cam_aliases=camera_aliases,
        # ride_aliases=ride_aliases,
    )


# test this
