# Dashcam Footage Photogrammetry
> [!CAUTION]
> Everything you see here is a subject to change.

Automatically extract I-frames from dashcam footage and mask out cars, pedestrians, vegetation, sky, etc. in order to get them ready for Photogrammetry.  
Since Segmentation model used expects image size to be 1024x1024, I-frames are split into overlapping 1024x1024 images, passed to Segmentation model and then merged back into their full size.

## Requirements
* ffmpeg
* Pillow
* tqdm
* keras-hub
* torch
* numpy
* pathvalidate

## Workflow
1. Create a folder structure using `utils/create_project.py`.
2. Add videos to `{project-name}/footage-raw` folder.
3. Extract keyframes using `utils/extract_keyframes.py`. 
4. Segment keyframes and create masks using `utils/segment_keyframes.py` (if masks are of poor quality use a bigger model in place of b0)
5. TODO: (optional) embed camera intrinsics and merge masks to fit
6. TODO: (optional) embed GPS info
7. (optional) scale down keyframes and masks using `utils/minimize_images.py`

## Scripts
1. `utils/utils.py` - helper functions
2. `utils/create_project.py` - used to create an empty folder structure for a project (a single map).
3. `utils/extract_keyframes.py` - used to extract keyframes (duh) from files in a project
4. `utils/segment_keyframes.py` - used to create masks from keyframes in order to use them in ex. Meshroom
5. `utils/minimize_images.py` - used to scale down keyframes and masks

## Endnotes
This project's scope got trimmed and it's development is on hold. It aimed to provide an end-to-end solution for conversion from dashcam footage to a playable BeamNG map. Main focus of this work was to provide an easy way to practice any real-life piece of road in the safety of a simulator.  
How it would have looked like:
1. Extract frames from dashcam footage - **DONE**
2. Mask moving objects (vehicles, pedestrians, vegetation, sky) using ML methods - **DONE**
3. Use Photogrammetry to recreate geometry - *problematic, as recording footage while driving a car at speed results in low overlap of I-frames*
4. Smooth out driving surfaces
5. Import to BeamNG (or Assetto Corsa, or your simulator of choice)

## Acknowledgments
This project uses:
- **SegFormer** model architecture ([Xie et al., 2021](https://doi.org/10.48550/arXiv.2105.15203)).
- Pre-trained weights trained on the **Cityscapes Dataset** ([Cordts et al.](https://www.cityscapes-dataset.com)).
- Implementation via [**KerasHub**](https://www.kaggle.com/models/keras/segformer/keras/segformer_b0_cityscapes_1024/3).
