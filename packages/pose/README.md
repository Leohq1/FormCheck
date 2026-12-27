# Pose estimation

Finds the player's joints in each video frame with MediaPipe. `services/compare` uses it for every upload and reference clip.

It needs a local Pose Landmarker model and never downloads one (see `.local/README.md`). The tests use a fake model.
