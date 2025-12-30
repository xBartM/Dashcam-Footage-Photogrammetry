import os
import subprocess
import argparse
from utils import input_non_empty
from utils import make_base_path


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Extract keyframes from videos from selected folder. Provide no arguments for interactive configuration."
    )
    parser.add_argument("--project-name", type=str, help="Project name")

    args = parser.parse_args()

    # Prompt for missing args:
    if args.project_name is None:
        args.project_name = input_non_empty("Enter project name: ")

    workdir = make_base_path(args.project_name)
    footage_path = os.path.join(workdir, "footage-raw")
    keyframes_path = os.path.join(workdir, "keyframes-raw")

    if not os.path.isdir(footage_path):
        raise OSError

    # Walk through ride/cam folders under footage-raw
    for subdir, dirs, files in os.walk(footage_path):
        # Check if subdir is a ride/cam* folder by pattern
        # check if there are files to process in current directory
        parts = subdir.split(os.sep)
        if (
            len(parts) >= 5
            and parts[-2].startswith("ride")
            and parts[-1].startswith("cam")
            and files
        ):
            output_dir = os.path.join(keyframes_path, parts[-2], parts[-1])
            os.makedirs(output_dir, exist_ok=True)
        else:
            continue

        # Process each video file in the current directory
        for file in files:
            input_file = os.path.join(subdir, file)
            # Output pattern for TIFF files
            output_pattern = os.path.join(output_dir, f"{os.path.splitext(file)[0]}-%05d.png") # TODO: consider exr

            # FFmpeg command to extract key frames as TIFF
            command = [
                "ffmpeg",
                "-i", input_file,
                "-vf", "select='eq(pict_type,I)'",
                "-vsync", "vfr",
                output_pattern
            ]

            print(f"Processing {input_file} -> {output_pattern}")
            subprocess.run(command, check=True)

