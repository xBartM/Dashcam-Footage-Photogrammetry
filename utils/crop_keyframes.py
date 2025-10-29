import os
import subprocess
import argparse
from utils import input_non_empty
from utils import make_base_path
from PIL import Image


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Crop keyframes from selected folder by a desired amount. Provide no arguments for interactive configuration."
    )
    parser.add_argument("--project-name", type=str, help="Project name")
    parser.add_argument("--px-left", type=int, help="Pixels to crop from the left")
    parser.add_argument("--px-top", type=int, help="Pixels to crop from the top")
    parser.add_argument("--px-right", type=int, help="Pixels to crop from the right")
    parser.add_argument("--px-bottom", type=int, help="Pixels to crop from the bottom")

    args = parser.parse_args()

    # Prompt for missing args:
    if args.project_name is None:
        args.project_name = input_non_empty("Enter project name: ")

    if args.px_left is None:
        args.px_left = int(input_non_empty("Pixels to crop from the left: "))

    if args.px_top is None:
        args.px_top = int(input_non_empty("Pixels to crop from the top: "))

    if args.px_right is None:
        args.px_right = int(input_non_empty("Pixels to crop from the right: "))

    if args.px_bottom is None:
        args.px_bottom = int(input_non_empty("Pixels to crop from the bottom: "))

    workdir = make_base_path(args.project_name)
    keyframes_path = os.path.join(workdir, "keyframes-raw")
    keyframes_cropped_path = os.path.join(workdir, "keyframes-cropped")

    if not os.path.isdir(keyframes_path):
        raise OSError

    # Walk through ride/cam folders under keyframes-raw
    for subdir, dirs, keyframe_files in os.walk(keyframes_path):
        # Check if subdir is a ride/cam* folder by pattern
        # check if there are files to process in current directory
        parts = subdir.split(os.sep)
        if not (
            len(parts) >= 5
            and parts[-2].startswith("ride")
            and parts[-1].startswith("cam")
            and keyframe_files
        ):
            continue

        output_dir = os.path.join(keyframes_cropped_path, parts[-2], parts[-1])
        os.makedirs(output_dir, exist_ok=True)

        # Process each keyframe file in the current directory
        for keyframe_file in keyframe_files:
            input_file = os.path.join(subdir, keyframe_file)
            output_file = os.path.join(output_dir, keyframe_file)

            try:
                with Image.open(input_file) as img:
                    width, height = img.size
                    cropped_img = img.crop(
                        (
                            args.px_left,
                            args.px_top,
                            width - args.px_right,
                            height - args.px_bottom,
                        )
                    )
                    cropped_img.save(output_file)

                    print(f"Saved cropped image to {output_file}")

            except Exception as e:
                print(f"Error processing file {keyframe_file}: {e}")
