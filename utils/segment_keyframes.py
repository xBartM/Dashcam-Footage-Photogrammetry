import os

os.environ["KERAS_BACKEND"] = "torch"
# import keras
import keras_hub
import numpy as np
import argparse
import logging
from tqdm import tqdm
from utils import input_non_empty, input_int_non_negative
from pathlib import Path
from PIL import Image, ImageOps

logger = logging.getLogger(__name__)


def subdivide_img_horizontal(img, chunk_size):
    if any(dimg < dchunk for dimg, dchunk in zip(img.size, chunk_size)):
        raise ValueError(
            "Subdivision cannot occur for images smaller than the chunk size. "
            f"Image size: {img.size}; Chunk size: {chunk_size}."
        )

    scaled_width, scaled_height = img.size
    chunk_width, chunk_height = chunk_size
    subs_horizontal = (scaled_width - 1) // chunk_width + 1  # TODO: min overlap > 1px
    subdivided_imgs = []
    overlap_width = (
        (chunk_width * subs_horizontal - scaled_width) / (subs_horizontal - 1)
        if subs_horizontal > 1
        else 0
    )

    for hidx in range(subs_horizontal):
        subdivided_imgs.append(
            img.crop(
                (
                    chunk_width * hidx - overlap_width * hidx,
                    0,
                    chunk_width * (hidx + 1) - overlap_width * hidx,
                    chunk_height,
                )
            )
        )

    return subdivided_imgs


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    )

    parser = argparse.ArgumentParser(
        description="Segment keyframes from selected folder. "
        "Optionally crop keyframes to hide dash/roof etc. "
        "Provide no arguments for an interactive configuration."
    )
    parser.add_argument("--project-name", type=str, help="Project name")
    parser.add_argument("--px-left", type=int, help="Pixels to crop from the left")
    parser.add_argument("--px-top", type=int, help="Pixels to crop from the top")
    parser.add_argument("--px-right", type=int, help="Pixels to crop from the right")
    parser.add_argument("--px-bottom", type=int, help="Pixels to crop from the bottom")

    args = parser.parse_args()
    if args.project_name is None:
        args.project_name = input_non_empty("Enter project name: ")
    if args.px_left is None:
        args.px_left = input_int_non_negative(
            "Enter a number of pixels to crop from the left", default=0
        )
    if args.px_top is None:
        args.px_top = input_int_non_negative(
            "Enter a number of pixels to crop from the top", default=0
        )
    if args.px_right is None:
        args.px_right = input_int_non_negative(
            "Enter a number of pixels to crop from the right", default=0
        )
    if args.px_bottom is None:
        args.px_bottom = input_int_non_negative(
            "Enter a number of pixels to crop from the bottom", default=300
        )

    workdir = Path(f"projects/{args.project_name}")
    keyframes_path = workdir / "keyframes-raw"
    if not os.path.isdir(keyframes_path):
        logger.critical(f"The following folder is missing: {keyframes_path}")
        raise OSError
    masks_path = workdir / "masks"
    masks_path.mkdir(parents=True, exist_ok=True)

    segmenter = keras_hub.models.SegFormerImageSegmenter.from_preset(
        "segformer_b0_cityscapes_1024"
    )
    # comment out classes that shouldn't be masked
    seg_classes = {
        # "road": 0,
        # "sidewalk": 1,
        # "building": 2,
        # "wall": 3,
        # "fence": 4,
        # "pole": 5,
        # "traffic light": 6,
        # "traffic sign": 7,
        # "vegetation": 8,
        # "terrain": 9,
        "sky": 10,
        "person": 11,
        "rider": 12,
        "car": 13,
        "truck": 14,
        "bus": 15,
        "train": 16,
        "motorcycle": 17,
        "bicycle": 18,
    }

    with os.scandir(keyframes_path) as kp:
        for entry in tqdm(kp, desc="Segmenting keyframes"):
            if entry.is_dir():
                continue

            input_keyframe = entry.path
            output_file = masks_path / entry.name

            try:
                with Image.open(input_keyframe) as img:
                    # remove unneeded information from the image
                    original_width, original_height = img.size
                    if original_width < original_height:
                        raise ValueError(
                            "Only landscape images are supported."
                        )  # consider transposing ?
                    cropped_img = img.crop(
                        (
                            args.px_left,
                            args.px_top,
                            original_width - args.px_right,
                            original_height - args.px_bottom,
                        )
                    )

                    # chosen segmenter outputs 1024x1024 masks; TODO: define chunk size early
                    cropped_aspect_ratio = cropped_img.size[0] / cropped_img.size[1]
                    scaled_img = cropped_img.resize(
                        (int(1024 * cropped_aspect_ratio), 1024), Image.LANCZOS
                    )

                    # preserve as much information by splitting the image into overlapping 1024x1024 images
                    subdivided_imgs = subdivide_img_horizontal(scaled_img, (1024, 1024))

                    # segment both images
                    # TODO: consider batch processing for better performance
                    submask_imgs = []
                    for subimg in subdivided_imgs:
                        np_subimg = np.array([subimg])  # shape (1, 1024, 1024, 3)
                        prediction = segmenter.predict(
                            np_subimg, verbose=0
                        )  # shape (1, 1024, 1024, 19)
                        segmentation = np.argmax(prediction, axis=-1)[
                            0
                        ]  # shape (1024, 1024)
                        masks = []
                        for class_id in seg_classes.values():
                            # Create a binary mask for the current class
                            class_mask = segmentation == class_id
                            # .astype(
                            #     np.uint8
                            # ) * 255  # scale to 0 or 255
                            masks.append(class_mask)

                        submask = np.logical_or.reduce(
                            masks, axis=0
                        )  # shape (1024, 1024)
                        submask_img = Image.fromarray(submask.astype(np.uint8) * 255)
                        submask_imgs.append(submask_img)

                    # select proper masks and merge them; # TODO: merge more that 2 subdivisions
                    scaled_width, scaled_height = scaled_img.size
                    if len(subdivided_imgs) == 1:
                        merged_img = submask_imgs[0]
                    elif len(subdivided_imgs) == 2:
                        left_unique = submask_imgs[0].crop(
                            (0, 0, scaled_width - 1024, scaled_height)
                        )
                        right_unique = submask_imgs[1].crop(
                            (1024 - (scaled_width - 1024), 0, 1024, scaled_height)
                        )
                        overlapping = [
                            submask_imgs[0].crop(
                                (scaled_width - 1024, 0, 1024, scaled_height)
                            ),
                            submask_imgs[1].crop(
                                (
                                    0,
                                    0,
                                    1024 - (scaled_width - 1024),
                                    scaled_height,
                                )
                            ),
                        ]
                        merged_overlapping = Image.blend(
                            overlapping[0], overlapping[1], 0.5
                        )
                        # if segmenter is unsure then consider the part masked
                        merged_overlapping = merged_overlapping.point(
                            lambda p: 255 if p != 0 else 0
                        )
                        # merge 2xuniqe,1xoverlapping,4xcropped
                        merged_img = scaled_img.copy()
                        merged_img.paste(left_unique, (0, 0))
                        merged_img.paste(merged_overlapping, (left_unique.size[0], 0))
                        merged_img.paste(
                            right_unique,
                            (left_unique.size[0] + merged_overlapping.size[0], 0),
                        )
                        upsized_img = merged_img.resize(cropped_img.size, Image.LANCZOS)

                        # merge cropped
                        mask = Image.new(
                            upsized_img.mode, (original_width, original_height)
                        )
                        # add mask to cropped region
                        mask.paste(
                            upsized_img, (args.px_left, args.px_top)
                        )  # TODO: fix cropped region mask (flip it's colour)
                    else:
                        raise NotImplementedError(
                            "Merging of more than 2 subdivided masks is not implemented."
                        )

                    # Meshroom expects BLACK as a masked out region - Meshroom can invert masks on it's own
                    mask = ImageOps.invert(mask)

                    mask.save(output_file)
                    # TODO: change this log message
                    logger.info(f"Saved cropped image to {output_file}")
            except Exception as e:
                logger.error(f"Error processing file {entry.name}: {e}")
