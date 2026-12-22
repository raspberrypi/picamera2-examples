# YOLO26n detection with ExecuTorch

Run YOLO26n on the Raspberry Pi 5 CPU using ExecuTorch and XNNPACK. These
commands use a camera, 64-bit Raspberry Pi OS Trixie and Python 3.13.

From the root of this repository, install Picamera2 and set up a Python
environment that can use the system camera and Qt packages.

```sh
sudo apt update
sudo apt install curl python3-venv python3-picamera2 python3-pyqt5 python3-opengl
cd examples/executorch
python3 -m venv --system-site-packages .venv
. .venv/bin/activate
python -m pip install 'torch==2.14.0' 'torchvision==0.29.0' --index-url https://download.pytorch.org/whl/cpu
python -m pip install 'executorch==1.5.1' 'ultralytics-opencv-headless==8.4.192'
```

Download the YOLO26n checkpoint and export it once.

```sh
curl -fL -o yolo26n.pt https://github.com/ultralytics/assets/releases/download/v8.4.0/yolo26n.pt &&
  echo '9b09cc8bf347f0fc8a5f7657480587f25db09b34bf33b0652110fb03a8ad4fef  yolo26n.pt' | sha256sum -c - &&
  python -c 'from ultralytics import YOLO; YOLO("yolo26n.pt").export(format="executorch", imgsz=640, nms=None)'
```

If you export on another machine, copy the entire `yolo26n_executorch_model`
directory here, including `model.pte` and `metadata.yaml`.
See the [Ultralytics ExecuTorch guide](https://docs.ultralytics.com/integrations/executorch/).

## Run the example

In `examples/executorch` with the virtual environment active, choose one of
the following commands. Press Ctrl+C to stop either preview.

**Terminal output** — Print detections for 100 frames and exit.

```sh
python detect.py --preview none --frames 100
```

**Desktop preview** — Run this in a terminal on the Pi's desktop to open a
window with labelled detections.

```sh
python detect.py
```

**Console preview** — If the Pi has a monitor but no desktop running, as on
Raspberry Pi OS Lite, use DRM/KMS to show detections on that monitor.

```sh
python detect.py --preview console
```

To use another YOLO detection export, pass its
`*_executorch_model` directory to `--model`.

## Licensing

The ExecuTorch export includes the YOLO26n weights from Ultralytics.
See the [Ultralytics licence](https://www.ultralytics.com/license) for the
terms of use and redistribution.
