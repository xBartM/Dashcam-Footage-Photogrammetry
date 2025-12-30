# Dashcam Footage to BeamNG Map
> [!CAUTION]
> Everything you see here is a subject to change.

This project aims to provide an end-to-end solution for conversion from dashcam footage to a playable BeamNG map. Main focus of this work is to provide an easy way to practice any real-life piece of road in the safety of a simulator.

## Workflow
1. Create a folder structure using `utils/create_project.py`.
2. Add videos to proper locations (`cam0` is a main camera, `ride0` is a main ride).
3. Extract keyframes using `utils/extract_keyframes.py`. 
4. (deprecated) Crop keyframes using `crop_keyframes.py` - useful when having text embedded on video, or part of the view is obscured (dash/roof visible). If there is no need to crop duplicate `keyframes-raw` folder and name it `keyframes-cropped` (yeah, I know).
4. TODO: Use image segmentation and labeling (mask out cars, sky, obcuring parts, pedestrians, label road type, pavement, potholes (?)) - ex. `keras/segformer/keras/segformer_b0_cityscapes_1024`
4. TODO: (optional) embed camera intrinsics and merge masks to fit
4. TODO: (optional) embed GPS info (script provided works with 70mai a510)

## Scripts
1. utils/utils.py - helper functions
2. utils/create_project.py - used to create an empty folder structure for a project (a single map).
3. utils/extract_keyframes.py - used to extract keyframes (duh) from files in a project
4. (deprecated) utils/crop_keyframes.py - used to crop extracted keyframes

## Endnotes
1. pathvalidate is optional - used only to clean up path names for the user