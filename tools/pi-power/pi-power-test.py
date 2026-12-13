#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Measure what a Pi Zero 2 W and its camera draw (issue #19; F19, D7).

Runs on the Pi. An inline USB meter does the measuring: this script creates each
load, checks that the load was real, asks for the meter's readings and keeps them.

    pi-power-test.py boot      after each of five cold boots
    pi-power-test.py idle      WiFi up, camera connected, nothing running
    pi-power-test.py stream    camera at full rate
    pi-power-test.py load      camera at full rate and all four cores loaded
    pi-power-test.py report    Markdown table for the issue

Each step takes --camera: zwo (USB, the default), hq (Pi HQ, IMX477) or imx296, both on
CSI. Each camera keeps its own results file, so run every step once per camera.

Needs: sudo apt install -y stress-ng, plus libasi (zwo) or python3-picamera2 (hq, imx296)
"""
import argparse
import csv
import ctypes as C
import pathlib
import subprocess
import sys
import threading
import time

FIELDS = ["step", "seconds", "max_a", "min_v", "fps", "max_temp_c", "min_mhz", "flags", "camera"]
DEFAULT_SECONDS = {"idle": 120, "stream": 300, "load": 600}
LIMIT_A = 1.0
BOOTS = 5
MIN_FPS = 5  # below this the camera is not really streaming
CAMERAS = ("zwo", "hq", "imx296")
CSI_SENSORS = {"hq": "imx477", "imx296": "imx296"}  # libcamera model names

# vcgencmd get_throttled: bits 16-19 stay set from the event until the next boot.
STICKY = {16: "under-voltage", 17: "clock-capped", 18: "throttled", 19: "soft-temp-limit"}


# --- ZWO ASI SDK (ASICamera2.h) ---

class CameraInfo(C.Structure):
    _fields_ = [
        ("Name", C.c_char * 64), ("CameraID", C.c_int),
        ("MaxHeight", C.c_long), ("MaxWidth", C.c_long),
        ("IsColorCam", C.c_int), ("BayerPattern", C.c_int),
        ("SupportedBins", C.c_int * 16), ("SupportedVideoFormat", C.c_int * 8),
        ("PixelSize", C.c_double), ("MechanicalShutter", C.c_int), ("ST4Port", C.c_int),
        ("IsCoolerCam", C.c_int), ("IsUSB3Host", C.c_int), ("IsUSB3Camera", C.c_int),
        ("ElecPerADU", C.c_float), ("BitDepth", C.c_int), ("IsTriggerCam", C.c_int),
        ("Unused", C.c_char * 16),
    ]


RAW8 = 0
GAIN, EXPOSURE, BANDWIDTH, HIGH_SPEED = 0, 1, 6, 14
EXPOSURE_US = 5000  # short, so the link sets the frame rate and not the exposure


class ZwoCamera:
    """Streams full frames on a thread and counts them."""

    def __init__(self, bandwidth):
        try:
            self.sdk = C.CDLL("libASICamera2.so.1")
        except OSError as e:
            sys.exit(f"ZWO library missing, run: sudo apt install -y libasi ({e})")
        self.sdk.ASISetControlValue.argtypes = [C.c_int, C.c_int, C.c_long, C.c_int]
        self.sdk.ASIGetVideoData.argtypes = [C.c_int, C.c_void_p, C.c_long, C.c_int]
        if self.sdk.ASIGetNumOfConnectedCameras() < 1:
            sys.exit("No ZWO camera found. Check the OTG adapter and `lsusb` (vendor 03c3).")
        info = CameraInfo()
        self.call("ASIGetCameraProperty", C.byref(info), 0)
        self.id, self.name = info.CameraID, info.Name.decode()
        self.call("ASIOpenCamera", self.id)
        self.call("ASIInitCamera", self.id)
        # ROI width must be a multiple of 8 and height a multiple of 2.
        w, h = info.MaxWidth // 8 * 8, info.MaxHeight // 2 * 2
        self.call("ASISetROIFormat", self.id, w, h, 1, RAW8)
        for control, value in ((GAIN, 0), (EXPOSURE, EXPOSURE_US),
                               (BANDWIDTH, bandwidth), (HIGH_SPEED, 1)):
            self.call("ASISetControlValue", self.id, control, value, 0)
        self.frame = C.create_string_buffer(w * h)
        self.frames = self.timeouts = 0
        self.started = False
        self.stopping = threading.Event()
        self.thread = threading.Thread(target=self.run, daemon=True)

    def call(self, name, *args):
        err = getattr(self.sdk, name)(*args)
        if err:
            sys.exit(f"{name} failed with ASI_ERROR_CODE {err}")

    def start(self):
        self.call("ASIStartVideoCapture", self.id)
        self.started = True
        self.began = time.monotonic()
        self.thread.start()

    def run(self):
        while not self.stopping.is_set():
            if self.sdk.ASIGetVideoData(self.id, self.frame, len(self.frame), 1000):
                self.timeouts += 1
                time.sleep(0.01)
            else:
                self.frames += 1

    def stop(self):
        self.stopping.set()
        self.thread.join(timeout=5)
        self.sdk.ASIStopVideoCapture(self.id)
        self.sdk.ASICloseCamera(self.id)

    def fps(self):
        return self.frames / (time.monotonic() - self.began)


# --- CSI camera through libcamera (picamera2) ---

def picamera2():
    try:
        from picamera2 import Picamera2
    except ImportError as e:
        sys.exit(f"picamera2 missing, run: sudo apt install -y python3-picamera2 ({e})")
    return Picamera2


def csi_found(camera, info):
    """True when libcamera lists the sensor that --camera names."""
    return any(i.get("Model", "").startswith(CSI_SENSORS[camera]) for i in info)


class CsiCamera:
    """Streams the sensor's largest mode at its top rate and counts frames.

    The raw stream is full size, so the CSI link and the ISP carry what a solve
    capture does; the processed stream is small, to fit the Zero's 512 MB.
    """

    def __init__(self):
        self.cam = picamera2()()
        mode = max(self.cam.sensor_modes, key=lambda m: m["size"][0] * m["size"][1])
        frame_us = int(1_000_000 / mode["fps"])
        self.cam.configure(self.cam.create_video_configuration(
            main={"size": (640, 480), "format": "YUV420"}, raw={"size": mode["size"]},
            buffer_count=3,
            controls={"ExposureTime": EXPOSURE_US, "AnalogueGain": 1.0,
                      "FrameDurationLimits": (frame_us, frame_us)}))
        self.name = self.cam.camera_properties.get("Model", "csi")
        self.frames = self.timeouts = 0
        self.started = False
        self.cam.post_callback = self.count

    def count(self, _request):
        self.frames += 1

    def start(self):
        self.cam.start()
        self.started = True
        self.began = time.monotonic()

    def stop(self):
        self.cam.stop()
        self.cam.close()

    def fps(self):
        return self.frames / (time.monotonic() - self.began)


# --- Pi state ---

def vcgencmd(*args):
    out = subprocess.run(["vcgencmd", *args], check=True, capture_output=True, text=True)
    return out.stdout.strip().split("=")[1]


def flags():
    bits = int(vcgencmd("get_throttled"), 16)
    return " ".join(name for bit, name in STICKY.items() if bits >> bit & 1) or "none"


def temp_c():
    return float(vcgencmd("measure_temp").split("'")[0])


def mhz():
    return int(vcgencmd("measure_clock", "arm")) // 1_000_000


def camera_on_usb():
    vendors = pathlib.Path("/sys/bus/usb/devices").glob("*/idVendor")
    return any(v.read_text().strip() == "03c3" for v in vendors)


def camera_found(camera):
    if camera == "zwo":
        return camera_on_usb()
    return csi_found(camera, picamera2().global_camera_info())


def open_camera(args):
    return ZwoCamera(args.bandwidth) if args.camera == "zwo" else CsiCamera()


def results_path(camera):
    return pathlib.Path.home() / f"pi-power-results-{camera}.csv"


# --- Steps ---

def ask(prompt):
    while True:
        try:
            return float(input(prompt))
        except ValueError:
            print("  a number, please, such as 0.62")


def save(row, camera):
    row["max_a"] = ask("Highest current on the meter (A): ")
    row["min_v"] = ask("Lowest voltage on the meter (V): ")
    results = results_path(camera)
    new = not results.exists()
    with results.open("a", newline="") as f:
        out = csv.DictWriter(f, FIELDS)
        if new:
            out.writeheader()
        out.writerow(row)
    print(f"Saved to {results}")
    if "under-voltage" in row["flags"]:
        print("WARNING: the Pi saw under-voltage, so it slowed down and drew less than it would.\n"
              "Use a shorter or thicker cable or a stronger supply, reboot, and repeat this step.")


def boot(args):
    uptime = float(pathlib.Path("/proc/uptime").read_text().split()[0])
    if uptime > 600:
        sys.exit("Up for over 10 minutes. Run this soon after a cold boot.")
    found = camera_found(args.camera)
    print(f"Camera ({args.camera}):", "yes" if found else "NO")
    if not found:
        sys.exit("Not saved: this boot had no camera, so it doesn't count.")
    save({"step": "boot", "seconds": round(uptime), "fps": "", "max_temp_c": temp_c(),
          "min_mhz": mhz(), "flags": flags(), "camera": args.camera}, args.camera)
    print("Next: sudo poweroff, wait for the green LED to stop, unplug for 10 seconds.")


def steady(args):
    seconds = args.seconds or DEFAULT_SECONDS[args.step]
    if not camera_found(args.camera):
        sys.exit(f"No {args.camera} camera found. Every step needs it connected.")
    camera = open_camera(args) if args.step != "idle" else None
    input("Reset the meter's max and min readings, then press Enter. ")
    stress = None
    temps, clocks = [], []
    try:
        if camera:
            camera.start()
        if args.step == "load":
            # Nice 10 keeps the camera at full rate while every core stays busy.
            stress = subprocess.Popen(
                ["nice", "-n", "10", "stress-ng", "--cpu", "4", "--cpu-method", "matrixprod",
                 "--quiet"])
        end = time.monotonic() + seconds
        while (left := end - time.monotonic()) > 0:
            time.sleep(min(1, left))
            temps.append(temp_c())
            clocks.append(mhz())
            if stress and stress.poll() is not None:
                sys.exit("stress-ng stopped early; step not saved.")
            rate = f"{camera.fps():5.1f} fps  " if camera else ""
            print(f"\r{left:4.0f} s left  {rate}{temps[-1]:.0f} C  {clocks[-1]} MHz  ",
                  end="", flush=True)
        fps = camera.fps() if camera else None
    finally:
        if stress:
            stress.terminate()
            stress.wait()
        if camera and camera.started:
            camera.stop()
    print()
    if camera:
        print(f"{camera.frames} frames, {camera.timeouts} timeouts")
        if fps < MIN_FPS:
            hint = "Try again with --bandwidth 40." if args.camera == "zwo" else \
                "Check the ribbon and `rpicam-hello --list-cameras`."
            sys.exit(f"Only {fps:.1f} fps, so this wasn't a real load; step not saved. {hint}")
    save({"step": args.step, "seconds": seconds, "fps": f"{fps:.1f}" if camera else "",
          "max_temp_c": max(temps), "min_mhz": min(clocks), "flags": flags(),
          "camera": camera.name if camera else args.camera}, args.camera)


def report(args):
    results = results_path(args.camera)
    if not results.exists():
        sys.exit(f"No results yet in {results}")
    with results.open(newline="") as f:
        rows = list(csv.DictReader(f))
    model = pathlib.Path("/proc/device-tree/model")
    issue = pathlib.Path("/etc/rpi-issue")
    print("- Board:", model.read_text().strip("\0") if model.exists() else "unknown")
    print("- Image:", issue.read_text().splitlines()[0] if issue.exists() else "unknown")
    print("- Camera:", args.camera)
    print("- Solver: none; `load` is the camera plus stress-ng on all four cores")
    print("- Meter, supply and cable: FILL IN\n")
    print("| Step | Time (s) | Highest A | Lowest V | fps | Max °C | Min MHz | Pi flags | Camera |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for r in rows:
        print("| " + " | ".join(r[f] for f in FIELDS) + " |")
    peak = max(float(r["max_a"]) for r in rows)
    # Under-voltage slows the Pi, so such a run reads low and has to be repeated.
    clean = [r["step"] for r in rows if "under-voltage" not in r["flags"]]
    boots = clean.count("boot")
    missing = [s for s in DEFAULT_SECONDS if s not in clean]
    print(f"\nHighest reading: {peak:.2f} A")
    if peak > LIMIT_A:
        print(f"ABOVE {LIMIT_A} A: review the Pi bay's limit before the schematic.")
    elif boots < BOOTS or missing:
        print(f"INCOMPLETE, counting only runs without under-voltage: {boots} of {BOOTS} boots; "
              f"steps missing: {', '.join(missing) or 'none'}")
    else:
        print(f"PASS: every step at or below {LIMIT_A} A.")


def parser():
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("step", choices=["boot", "idle", "stream", "load", "report"])
    p.add_argument("--camera", choices=CAMERAS, default="zwo",
                   help="zwo (USB), hq or imx296 (CSI); default zwo")
    p.add_argument("--seconds", type=int, help="override the step's length")
    p.add_argument("--bandwidth", type=int, default=80,
                   help="ZWO USB bandwidth, 40-100 (default 80)")
    return p


def main():
    args = parser().parse_args()
    {"boot": boot, "report": report}.get(args.step, steady)(args)


if __name__ == "__main__":
    main()
