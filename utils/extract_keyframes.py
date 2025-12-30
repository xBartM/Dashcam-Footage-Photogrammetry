import os
import subprocess
import argparse
from pathlib import Path
from utils import input_non_empty


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Extract keyframes from videos from selected folder. Provide no arguments for interactive configuration."
    )
    parser.add_argument("--project-name", type=str, help="Project name")

    args = parser.parse_args()

    # Prompt for missing args:
    if args.project_name is None:
        args.project_name = input_non_empty("Enter project name: ")

    workdir = Path(f"projects/{args.project_name}")
    footage_path = workdir / "footage-raw"
    if not os.path.isdir(footage_path):
        raise OSError  # TODO: log this
    keyframes_path = workdir / "keyframes-raw"
    keyframes_path.mkdir(parents=True, exist_ok=True)

    with os.scandir(footage_path) as fp:
        for entry in fp:
            if entry.is_dir():
                continue

            input_video = entry.path
            output_pattern = (
                keyframes_path / f"{os.path.splitext(entry.name)[0]}-%05d.png"
            )  # TODO: consider exr - PIL doesn't support it
            command = [
                "ffmpeg",
                "-i",
                input_video,
                "-vf",
                "select='eq(pict_type,I)'",
                "-vsync",
                "vfr",
                output_pattern,
            ] # TODO: fix sRGB; add downscale; change PNG compression level (?)

            print(f"Processing {input_video} -> {output_pattern}")
            subprocess.run(command, check=True)
