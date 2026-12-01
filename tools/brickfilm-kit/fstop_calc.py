#!/usr/bin/env python3
"""Depth-of-field helpers for miniature (macro) scenes in Blender.

At 8-15 cm from a 4 cm figure, a normal f-stop (f/2.8-f/11) leaves only a few
millimetres sharp and the whole face looks soft.  Pick the sharp zone you need
and compute the f-stop for it, or check what a given f-stop does.

    # sharp zone of +-5.5 mm around a face at 11 cm with an 85 mm lens, 1920 px wide
    python fstop_calc.py sharp --lens 85 --distance 0.105 --half-depth 0.0055 --width 1920

    # blur circle on the sensor for a background object 6 cm behind the focus plane
    python fstop_calc.py blur --lens 50 --fstop 11 --focus 0.11 --object 0.17
"""
from __future__ import annotations

import argparse


def fstop_for_sharp_zone(lens_mm: float, distance_m: float, half_depth_m: float,
                         width_px: int = 1920, tolerance_px: float = 1.6, sensor_mm: float = 36.0) -> float:
    """f-stop that keeps +-half_depth_m around the focus plane within tolerance_px of blur."""
    pixel_on_subject = tolerance_px * sensor_mm * distance_m / (lens_mm * width_px)  # metres at the focus plane
    aperture_m = pixel_on_subject * distance_m / half_depth_m                        # entrance pupil diameter
    return max(2.8, min(220.0, lens_mm / (aperture_m * 1000.0)))


def blur_circle_mm(lens_mm: float, fstop: float, focus_m: float, object_m: float) -> float:
    """Diameter of the blur circle on the sensor (mm) for an object at object_m when focused at focus_m."""
    f = lens_mm / 1000.0
    c = f * f / (fstop * (focus_m - f)) * abs(object_m - focus_m) / object_m
    return c * 1000.0


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="mode", required=True)
    sharp = sub.add_parser("sharp", help="f-stop for a required sharp zone")
    sharp.add_argument("--lens", type=float, required=True, help="focal length in mm")
    sharp.add_argument("--distance", type=float, required=True, help="camera to focus plane, metres")
    sharp.add_argument("--half-depth", type=float, required=True, help="half of the zone that must stay sharp, metres")
    sharp.add_argument("--width", type=int, default=1920, help="render width in px")
    sharp.add_argument("--tolerance", type=float, default=1.6, help="acceptable blur in px (default 1.6)")
    blur = sub.add_parser("blur", help="blur circle for an object off the focus plane")
    blur.add_argument("--lens", type=float, required=True)
    blur.add_argument("--fstop", type=float, required=True)
    blur.add_argument("--focus", type=float, required=True, help="focus distance, metres")
    blur.add_argument("--object", type=float, required=True, help="object distance, metres")
    args = parser.parse_args()
    if args.mode == "sharp":
        value = fstop_for_sharp_zone(args.lens, args.distance, args.half_depth, args.width, args.tolerance)
        print(f"f/{value:.1f}")
    else:
        c = blur_circle_mm(args.lens, args.fstop, args.focus, args.object)
        print(f"blur circle {c:.3f} mm on a 36 mm sensor (about {c / 36 * 1920:.1f} px at 1920 wide)")


if __name__ == "__main__":
    main()
