import os

os.environ["KERAS_BACKEND"] = "torch"
# import keras
import keras_hub
import numpy as np
import argparse
from tqdm import tqdm
from utils import input_non_empty
from utils import make_base_path
from PIL import Image, ImageOps


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Segment keyframes from selected folder. "
        "Optionally crop keyframes to hide dash/roof etc. "
        "Provide no arguments for interactive configuration."
    )
    parser.add_argument("--project-name", type=str, help="Project name")
    parser.add_argument(
        "--px-left", type=int, default=0, help="Pixels to crop from the left"
    )
    parser.add_argument(
        "--px-top", type=int, default=0, help="Pixels to crop from the top"
    )
    parser.add_argument(
        "--px-right", type=int, default=0, help="Pixels to crop from the right"
    )
    parser.add_argument(
        "--px-bottom", type=int, default=300, help="Pixels to crop from the bottom"
    )

    args = parser.parse_args()
    if args.project_name is None:
        args.project_name = input_non_empty("Enter project name: ")

    workdir = make_base_path(args.project_name)
    keyframes_path = os.path.join(workdir, "keyframes-raw")
    masks_path = os.path.join(workdir, "masks")
    if not os.path.isdir(keyframes_path):
        raise OSError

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

        output_dir = os.path.join(masks_path, parts[-2], parts[-1])
        os.makedirs(output_dir, exist_ok=True)

        # Process each keyframe file in the current directory
        for keyframe_file in tqdm(keyframe_files, desc=output_dir):
            input_file = os.path.join(subdir, keyframe_file)
            output_file = os.path.join(output_dir, keyframe_file)

            try:
                with Image.open(input_file) as img:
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

                    # prepare the image for segmenter
                    cropped_aspect_ratio = cropped_img.size[0] / cropped_img.size[1]
                    downsized_img = cropped_img.resize(
                        (int(1024 * cropped_aspect_ratio), 1024), Image.LANCZOS
                    )

                    # preserve as much information by splitting the image into overlapping 1024x1024 images
                    downsized_width, downsized_height = downsized_img.size
                    subdivisions = (downsized_width - 1) // 1024 + 1
                    subdivided_imgs = []
                    if subdivisions == 1:
                        subdivided_imgs.append(downsized_img)
                    elif subdivisions == 2:
                        # first on px=0, last on px=r_width-1024
                        subdivided_imgs.append(
                            downsized_img.crop((0, 0, 1024, downsized_height))
                        )
                        subdivided_imgs.append(
                            downsized_img.crop(
                                (
                                    downsized_width - 1024,
                                    0,
                                    downsized_width,
                                    downsized_height,
                                )
                            )
                        )
                    else:
                        raise NotImplementedError(
                            "Ultrawide images are not applicable to my problem at the moment. "
                            "Logic here should be easy though."
                            "TODO: rear cam + crop gives ultrawide image -.-"
                        )

                    # segment both images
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

                    # select proper masks and merge them
                    if subdivisions == 1:
                        merged_img = submask_imgs[0]
                    elif subdivisions == 2:
                        left_unique = submask_imgs[0].crop(
                            (0, 0, downsized_width - 1024, downsized_height)
                        )
                        right_unique = submask_imgs[1].crop(
                            (1024 - (downsized_width - 1024), 0, 1024, downsized_height)
                        )
                        overlapping = [
                            submask_imgs[0].crop(
                                (downsized_width - 1024, 0, 1024, downsized_height)
                            ),
                            submask_imgs[1].crop(
                                (
                                    0,
                                    0,
                                    1024 - (downsized_width - 1024),
                                    downsized_height,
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
                        merged_img = downsized_img.copy()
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
                        )  # this is untested
                    else:
                        raise NotImplementedError(
                            "Merging of more than 2 subdivided masks is not implemented."
                        )

                    # Meshroom expects BLACK as a masked out region
                    mask = ImageOps.invert(mask)

                    mask.save(output_file)
                    print(f"Saved cropped image to {output_file}")
                    pass
            except Exception as e:
                print(f"Error processing file {keyframe_file}: {e}")
