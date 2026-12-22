#!/usr/bin/env python3
"""Detect objects on camera frames with a YOLO26n ExecuTorch export."""

import argparse
from pathlib import Path

import cv2
from picamera2 import MappedArray, Picamera2, Preview
from ultralytics import YOLO


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--model", type=Path, default=Path("yolo26n_executorch_model"), help="ExecuTorch export directory"
    )
    parser.add_argument(
        "--preview", choices=("desktop", "console", "none"), default="desktop",
        help=(
            "desktop opens a Qt window using OpenGL (default). "
            "console uses Linux DRM to draw directly on an attached monitor without a desktop. "
            "none skips the display and prints detections to the terminal."
        ),
    )
    parser.add_argument("--frames", type=int, default=0, help="Number of frames, or 0 to run until Ctrl+C")
    args = parser.parse_args()
    if args.frames < 0:
        parser.error("--frames must be zero or greater")
    if not (args.model / "model.pte").is_file() or not (args.model / "metadata.yaml").is_file():
        parser.error("--model must be an ExecuTorch export containing model.pte and metadata.yaml")

    model = YOLO(str(args.model), task="detect")
    detections = []

    def draw_detections(request):
        with MappedArray(request, "main") as image:
            for label, score, (x1, y1, x2, y2) in detections:
                cv2.rectangle(image.array, (x1, y1), (x2, y2), (0, 255, 0), 2)
                text = f"{label} {score:.2f}"
                cv2.putText(image.array, text, (x1, max(16, y1 - 4)), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)

    with Picamera2() as camera:
        # The streams have matching coordinates. Picamera2's RGB888 delivers BGR bytes to YOLO.
        main_stream = {"size": (640, 480), "format": "XRGB8888"}
        inference_stream = {"size": (640, 480), "format": "RGB888"}
        camera.configure(camera.create_preview_configuration(main=main_stream, lores=inference_stream))
        if args.preview != "none":
            camera.pre_callback = draw_detections
            camera.start_preview(Preview.QTGL if args.preview == "desktop" else Preview.DRM)
        camera.start()
        frames = 0
        while args.frames == 0 or frames < args.frames:
            frame = camera.capture_array("lores")
            result = model.predict(frame, device="cpu", rect=False, iou=0.45, verbose=False)[0]
            detections = [
                (result.names[int(cls)], score, (round(x1), round(y1), round(x2), round(y2)))
                for x1, y1, x2, y2, score, cls in result.boxes.data.tolist()
            ]
            if args.preview == "none":
                print(detections)
            frames += 1


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
