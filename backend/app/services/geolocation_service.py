"""Drone camera geolocation estimator.

Important: Drone GPS alone is NOT the exact coordinate of every tree in an oblique or wide-FOV image.
This module estimates ground-projected tree coordinates from drone GPS, altitude, gimbal pitch,
and yaw, and explicitly marks results as approximate unless RTK/PPK + camera calibration are active.
"""

from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass
class TreeGeolocationEstimate:
    estimated_latitude: float
    estimated_longitude: float
    precision_label: str
    ground_offset_meters: float


class GeolocationService:
    """Projects aerial detection coordinates to approximate WGS84 tree locations."""

    EARTH_RADIUS_M = 6_378_137.0

    def estimate_tree_coordinates(
        self,
        drone_lat: float,
        drone_lon: float,
        altitude_m: float = 40.0,
        gimbal_pitch_deg: float = -75.0,
        camera_yaw_deg: float = 0.0,
        rtk_available: bool = False,
    ) -> TreeGeolocationEstimate:
        # Horizontal ground offset from nadir based on gimbal tilt (pitch = -90 is straight down)
        tilt_from_nadir_rad = math.radians(max(0.0, min(60.0, 90.0 + gimbal_pitch_deg)))
        ground_offset_m = altitude_m * math.tan(tilt_from_nadir_rad)

        yaw_rad = math.radians(camera_yaw_deg)
        north_m = ground_offset_m * math.cos(yaw_rad)
        east_m = ground_offset_m * math.sin(yaw_rad)

        d_lat = (north_m / self.EARTH_RADIUS_M) * (180.0 / math.pi)
        d_lon = (east_m / (self.EARTH_RADIUS_M * math.cos(math.radians(drone_lat)))) * (180.0 / math.pi)

        est_lat = round(drone_lat + d_lat, 6)
        est_lon = round(drone_lon + d_lon, 6)

        if rtk_available:
            precision = "RTK/PPK Georeferenced (camera-calibrated)"
        else:
            precision = f"Approximate (non-RTK, ~{round(max(2.5, ground_offset_m * 0.25), 1)}m uncertainty)"

        return TreeGeolocationEstimate(
            estimated_latitude=est_lat,
            estimated_longitude=est_lon,
            precision_label=precision,
            ground_offset_meters=round(ground_offset_m, 2),
        )
