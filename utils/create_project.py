import argparse
from pathlib import Path

def create_project(start_pos, end_pos, num_cameras, num_rides):
    """
    Create a folder structure under projects/{start_pos}-{end_pos}/footage-raw.

    For each ride and camera, a folder is created:
    projects/{start_pos}-{end_pos}/footage-raw/ride{ride_num}/cam{cam_num}
    """
    base_path = Path(f"projects/{start_pos}-{end_pos}/footage-raw")
    
    for ride_num in range(num_rides):
        for cam_num in range(num_cameras):
            folder_path = base_path / f"ride{ride_num}" / f"cam{cam_num}"
            folder_path.mkdir(parents=True, exist_ok=True)
            print(f"Created folder: {folder_path}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Create folder structure for footage.")
    parser.add_argument("start_pos", type=str, help="Starting position")
    parser.add_argument("end_pos", type=str, help="Ending position")
    parser.add_argument("num_cameras", type=int, help="Number of cameras")
    parser.add_argument("num_rides", type=int, help="Number of rides")

    args = parser.parse_args()
    
    create_project(args.start_pos, args.end_pos, args.num_cameras, args.num_rides)
