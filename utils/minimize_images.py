import os
import argparse
import logging
from PIL import Image
from pathlib import Path
from utils import input_non_empty, input_int_non_negative

logger = logging.getLogger(__name__)

if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    )

    parser = argparse.ArgumentParser(
        description="Downsize keyframes and masks from selected project folder while "
        "maintaining aspect ratio. Provide no arguments for interactive configuration."
    )
    parser.add_argument("--project-name", type=str, help="Project name")
    parser.add_argument(
        "--min-dim", type=int, help="Minimal number of pixels in any dimension"
    )

    args = parser.parse_args()
    if args.project_name is None:
        args.project_name = input_non_empty("Enter project name: ")
    if args.min_dim is None:
        args.min_dim = input_int_non_negative(
            "Enter minimal number of pixels in any dimension: ", default=1024
        )

    workdir = Path(f"projects/{args.project_name}")
    keyframes_path = workdir / "keyframes-raw"
    if not os.path.isdir(keyframes_path):
        logger.critical(f"The following folder is missing: {keyframes_path}")
        raise OSError
    masks_path = workdir / "masks"
    if not os.path.isdir(masks_path):
        logger.critical(f"The following folder is missing: {masks_path}")
        raise OSError
    keyframes_min_path = workdir / "keyframes-min"
    keyframes_min_path.mkdir(parents=True, exist_ok=True)
    masks_min_path = workdir / "masks-min"
    masks_min_path.mkdir(parents=True, exist_ok=True)

    # TODO: masks
    with os.scandir(keyframes_path) as kp:
        entries = list(kp)
        total_entries = len(entries)
        for index, entry in enumerate(entries, start=1):
            if entry.is_dir():
                continue

            input_keyframe = entry.path
            output_keyframe = keyframes_min_path / entry.name

            logger.info(
                f"Processing file {index}/{total_entries}: {input_keyframe} -> {output_keyframe}"
            )
            try:
                with Image.open(input_keyframe) as keyframe:
                    aspect_ratio = keyframe.size[0] / keyframe.size[1]
                    scaled_img = keyframe.resize(
                        (int(args.min_dim * aspect_ratio), args.min_dim),
                        Image.LANCZOS,
                    )
                    scaled_img.save(output_keyframe)
            except Exception as e:
                logger.error(f"Error processing file {entry.name}: {e}")

    with os.scandir(masks_path) as mp:
        entries = list(mp)
        total_entries = len(entries)
        for index, entry in enumerate(entries, start=1):
            if entry.is_dir():
                continue

            input_mask = entry.path
            output_mask = masks_min_path / entry.name

            logger.info(
                f"Processing file {index}/{total_entries}: {input_mask} -> {output_mask}"
            )
            try:
                with Image.open(input_mask) as mask:
                    aspect_ratio = mask.size[0] / mask.size[1]
                    scaled_img = mask.resize(
                        (int(args.min_dim * aspect_ratio), args.min_dim),
                        Image.LANCZOS,
                    )
                    scaled_img.save(output_mask)
            except Exception as e:
                logger.error(f"Error processing file {entry.name}: {e}")