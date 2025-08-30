# Dashcam Footage to BeamNG Map
> [!CAUTION]
> Everything you see here is a subject to change.

This project aims to provide an end-to-end solution for conversion from dashcam footage to a playable BeamNG map. Main focus of this work is to provide an easy way to practice any real-life piece of road in the safety of a simulator.

## Workflow
1. Create a folder structure using utils/create_project.py.
2. Add videos to proper locations (cam0 is a main camera, ride0 is a main ride).
3. Extract keyframes using utils/extract_keyframes.py 
4. (optional) embed GPS info (script provided works with 70mai a510)
4. Use image segmentation and labeling (cut out cars, sky, obcuring parts, pedestrians, label road type, pavement, potholes (?))

## Scripts
1. utils/utils.py - helper functions
2. utils/create_project.py - used to create an empty folder structure for a project (a single map).
3. utils/extract_keyframes.py - used to extract keyframes (duh) from files in a project
