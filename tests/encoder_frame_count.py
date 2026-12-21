#!/usr/bin/python3

# Check that every frame given to an encoder comes out of it, including the
# last ones in flight when the encoder stops. Each encoder is stopped several
# times, both with the camera still running and after the camera has stopped,
# as losing the final frame may depend on exactly when the stop happens.
# Also check that encoders stop promptly.

import sys
import time

from picamera2 import Picamera2
from picamera2.encoders import H264Encoder, JpegEncoder, MJPEGEncoder
from picamera2.outputs import Output

RUNS = 6
MAX_STOP_TIME = 0.1  # the average time to stop each encoder, in seconds


class CountingOutput(Output):
    """An output that counts frames, and discards them."""

    def __init__(self):
        super().__init__()
        self.count = 0

    def outputframe(self, frame, keyframe=True, timestamp=None, packet=None, audio=False):
        self.count += 1


picam2 = Picamera2()
picam2.configure(picam2.create_video_configuration({"size": (1280, 720), "format": "YUV420"}))
picam2.start()
picam2.capture_metadata()  # wait for the camera to start delivering frames

encoders = [("H.264", lambda: H264Encoder(bitrate=5000000)),
            ("MJPEG", lambda: MJPEGEncoder(bitrate=10000000)),
            ("JPEG", lambda: JpegEncoder())]
failures = 0
stop_failures = 0

for name, make_encoder in encoders:
    for camera_first in (False, True):
        stop_time = 0
        for i in range(RUNS):
            encoder = make_encoder()
            output = CountingOutput()
            picam2.start_encoder(encoder, output)
            # Add a bit of randomness to the recording time.
            time.sleep(0.2 + i * 0.013)
            if camera_first:
                picam2.stop()
            t0 = time.monotonic()
            picam2.stop_encoder(encoder)
            stop_time += time.monotonic() - t0
            if camera_first:
                picam2.start()
                picam2.capture_metadata()
            n_in, n_out = encoder.frames_encoded, output.count
            if n_in != n_out or n_in == 0:
                failures += 1
                when = "camera stopped first" if camera_first else "camera running"
                print(f"{name} ({when}), run {i}: {n_in} frames in, {n_out} out")
        stop_time /= RUNS
        if stop_time > MAX_STOP_TIME:
            stop_failures += 1
            when = "camera stopped first" if camera_first else "camera running"
            print(f"{name} ({when}): took {stop_time * 1000:.0f}ms to stop on average")

picam2.stop()

if failures:
    print(f"FAILED: {failures} of {len(encoders) * 2 * RUNS} runs lost frames")
if stop_failures:
    print(f"FAILED: {stop_failures} of {len(encoders) * 2} encoder tests were slow to stop")
if failures or stop_failures:
    sys.exit(1)
print("All frames came out of the encoders, and they stopped promptly")
