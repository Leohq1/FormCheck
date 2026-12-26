# MeTRAbs (vendored)

The parts of MeTRAbs that turn one picture and one person box into 3D joints. Only `formcheck_compare/pose3d_worker.py` uses them.

- **Origin:** the `metrabs_pytorch` folder of https://github.com/isarandi/metrabs (`master` branch), by István Sárándi.
- **Licence of the code:** MIT, see `LICENSE`. `efficientnet.py` was adapted by the author from torchvision, which is BSD 3-Clause, see `LICENSE-torchvision`.
- **Licence of the models:** the author says the trained models are for **non-commercial use only**, because of the data they were trained on. They are not in this repository.

## What was changed

- All files are in one folder, so imports are relative. `models/util.py` is now `model_util.py`.
- `util.py` is written for this app. It replaces the original settings loader (hydra) and `JointInfo` from posepile.
- `metrabs.py`, `ptu3d.py`: two `einops` calls are written in plain PyTorch.
- `metrabs.py`: posepile's `DATA_ROOT` is `None`. It is only used with affine weights, which this model does not have.
- `multiperson_model.py`: the person detector is removed, because boxes are always given. The half-precision GPU block is removed, so it runs on the processor. Boxes are passed on as a list.

Nothing else was changed, including unused code, so it can still be compared with the original.
