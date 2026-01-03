# Dashcam Footage to BeamNG Map
> [!CAUTION]
> Everything you see here is a subject to change.

This project aims to provide an end-to-end solution for conversion from dashcam footage to a playable BeamNG map. Main focus of this work is to provide an easy way to practice any real-life piece of road in the safety of a simulator.

## Workflow
1. Create a folder structure using `utils/create_project.py`.
2. Add videos to `{project-name}/footage-raw` folder.
3. Extract keyframes using `utils/extract_keyframes.py`. 
4. (deprecated) Crop keyframes using `crop_keyframes.py` - useful when having text embedded on video, or part of the view is obscured (dash/roof visible). If there is no need to crop duplicate `keyframes-raw` folder and name it `keyframes-cropped` (yeah, I know).
4. Segment keyframes and create masks using `utils/segment_keyframes.py`
4. TODO: (optional) embed camera intrinsics and merge masks to fit
4. TODO: (optional) embed GPS info (script provided works with 70mai a510)
4. (optional) scale down keyframes using `utils/minimize_images.py`
4. (Meshroom specific) tick "invert mask", change "min 2d motion" to more than 0

## Scripts
1. `utils/utils.py` - helper functions
2. `utils/create_project.py` - used to create an empty folder structure for a project (a single map).
3. `utils/extract_keyframes.py` - used to extract keyframes (duh) from files in a project
4. (deprecated) utils/crop_keyframes.py - used to crop extracted keyframes
4. `utils/segment_keyframes.py` - used to create masks from keyframes in order to use them in ex. Meshroom
5. `utils/minimize_images.py` - used to scale down keyframes and masks

## Endnotes
1. pathvalidate is optional - used only to clean up path names for the user