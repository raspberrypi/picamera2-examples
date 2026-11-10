# Arm YOLO26n object detection

Run the Arm YOLO26n detector on a Raspberry Pi 5 with a camera and 64-bit
Raspberry Pi OS Trixie.

## Install the detector

From the root of this repository, run the installer.

```sh
cd examples/arm
./install.sh
```

## Run the example

In `examples/arm`, choose one of the following commands. Press Ctrl+C to stop
either preview.

**Terminal output** — Print detections for 100 frames and exit.

```sh
python3 detect.py --preview none --frames 100
```

**Desktop preview** — Run this in a terminal on the Pi's desktop to open a
window with labelled detections.

```sh
python3 detect.py
```

**Console preview** — If the Pi has a monitor but no desktop running, as on
Raspberry Pi OS Lite, use DRM/KMS to show detections on that monitor.

```sh
python3 detect.py --preview console
```

The detector loads the model from `/usr/share/arm-yolo26n/` by default.
Use `--model` to select another converted model directory.

## Licensing

The Arm model package contains converted YOLO26n weights from Ultralytics.
See the [Ultralytics licence](https://www.ultralytics.com/license) for the
terms of use and redistribution.
