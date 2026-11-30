import math
from dataclasses import dataclass
from typing import Tuple
import numpy as np
import trimesh


@dataclass
class FlangeSpec:
    outer_radius: float = 50.0
    inner_radius: float = 20.0
    thickness: float = 10.0
    bolt_circle_radius: float = 35.0
    bolt_hole_radius: float = 4.0
    num_bolts: int = 6


def create_solid_ring(spec: FlangeSpec) -> trimesh.Trimesh:
    """Create the base annular ring (without bolt holes)."""
    if spec.inner_radius >= spec.outer_radius:
        raise ValueError("inner_radius must be smaller than outer_radius")
    if spec.thickness <= 0:
        raise ValueError("thickness must be positive")

    ring = trimesh.creation.annulus(
        r_min=spec.inner_radius,
        r_max=spec.outer_radius,
        height=spec.thickness,
        sections=64,
    )
    return ring


def create_flange(spec: FlangeSpec) -> trimesh.Trimesh:
    """
    Generate a 3D flange with evenly spaced bolt holes around bolt_circle_radius.

    TODO (for Devin):
    1. Currently this returns only the solid ring without subtracting the bolt holes.
    2. Subtract `spec.num_bolts` cylindrical holes of radius `spec.bolt_hole_radius`
       centered at `spec.bolt_circle_radius` around the Z-axis.
    3. Ensure the resulting mesh is watertight and has valid volume.
    """
    return create_solid_ring(spec)


def validate_wall_thickness(spec: FlangeSpec, min_wall: float = 3.0) -> Tuple[bool, str]:
    """
    Check whether the flange satisfies minimum radial wall thickness around bolt holes.

    TODO (for Devin):
    - Inner clearance = (bolt_circle_radius - bolt_hole_radius) - inner_radius
    - Outer clearance = outer_radius - (bolt_circle_radius + bolt_hole_radius)
    - Return (True, "OK") if both clearances >= min_wall, else (False, reason).
    """
    return True, "Not implemented yet"


def export_stl(mesh: trimesh.Trimesh, output_path: str) -> None:
    mesh.export(output_path)
