#!/usr/bin/env python3
"""Detect objects with the Arm YOLO26n runtime on Raspberry Pi 5."""

import argparse
from pathlib import Path

import cv2
from arm_yolo26n import DetectorConfig, Yolo26Detector
from picamera2 import MappedArray, Picamera2, Preview


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--model", type=Path, default=Path("/usr/share/arm-yolo26n"),
        help="Directory containing the converted Arm model (default: %(default)s)",
    )
    parser.add_argument(
        "--preview", choices=("desktop", "console", "none"), default="desktop",
        help=(
            "desktop opens a Qt window using OpenGL (default). "
            "console uses Linux DRM to draw directly on an attached monitor without a desktop. "
            "none skips the display and prints detections to the terminal."
        ),
    )
    parser.add_argument("--frames", type=int, default=0, help="Number of frames to process (0 runs until Ctrl+C)")
    args = parser.parse_args()
    if args.frames < 0:
        parser.error("--frames must be zero or greater")

    detections = ()

    def draw_detections(request):
        with MappedArray(request, "main") as image:
            for obj in detections:
                x1, y1, x2, y2 = map(round, obj.box)
                label = f"{obj.class_name} {obj.confidence:.2f}"
                cv2.rectangle(image.array, (x1, y1), (x2, y2), (0, 255, 0), 2)
                cv2.putText(image.array, label, (x1, max(16, y1 - 4)), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)

    with Yolo26Detector(model=args.model, config=DetectorConfig(multi_label=False)) as detector:
        with Picamera2() as camera:
            # Matching stream sizes keep detection boxes in preview coordinates.
            # Use XRGB8888 for both previews because QtGL doesn't support 24-bit RGB.
            # Picamera2 gives the detector RGB888 pixels in BGR byte order.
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
                detections = detector.detect(frame, pixel_format="BGR").detections
                if args.preview == "none":
                    print(detections)
                frames += 1


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
