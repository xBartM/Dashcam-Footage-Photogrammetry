import os
import subprocess
import argparse
import logging
from pathlib import Path
from utils import input_non_empty

logger = logging.getLogger(__name__)

if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    )

    parser = argparse.ArgumentParser(
        description="Extract keyframes from videos from selected folder. Provide no arguments for interactive configuration."
    )
    parser.add_argument("--project-name", type=str, help="Project name")

    args = parser.parse_args()
    if args.project_name is None:
        args.project_name = input_non_empty("Enter project name: ")

    workdir = Path(f"projects/{args.project_name}")
    footage_path = workdir / "footage-raw"
    if not os.path.isdir(footage_path):
        logger.critical(f"The following folder is missing: {footage_path}")
        raise OSError
    keyframes_path = workdir / "keyframes-raw"
    keyframes_path.mkdir(parents=True, exist_ok=True)

    with os.scandir(footage_path) as fp:
        entries = list(fp)
        total_entries = len(entries)
        for index, entry in enumerate(entries, start=1):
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
                "-vsync",  # TODO: "-vsync is deprecated. Use -fps_mode"
                "vfr",
                output_pattern,
            ]  # TODO: fix sRGB; add downscale; change PNG compression level (?)
            # TODO: "deprecated pixel format used, make sure you did set range correctly"
            # TODO: upgrade ffmpeg/build from source

            logger.info(
                f"Processing video {index}/{total_entries}: {input_video} -> {output_pattern}"
            )
            subprocess.run(command, check=True)
