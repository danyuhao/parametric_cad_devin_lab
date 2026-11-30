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
    """Generate a 3D flange with evenly spaced bolt holes around bolt_circle_radius."""
    if spec.num_bolts < 0:
        raise ValueError("num_bolts must be non-negative")
    if spec.num_bolts > 0 and spec.bolt_hole_radius <= 0:
        raise ValueError("bolt_hole_radius must be positive")

    ring = create_solid_ring(spec)
    if spec.num_bolts == 0:
        return ring

    # Make holes taller than the ring so the cut fully passes through both faces.
    hole_height = spec.thickness * 1.5
    flange = ring
    for i in range(spec.num_bolts):
        angle = 2.0 * math.pi * i / spec.num_bolts
        hole = trimesh.creation.cylinder(
            radius=spec.bolt_hole_radius,
            height=hole_height,
            sections=64,
        )
        hole.apply_translation(
            [
                spec.bolt_circle_radius * math.cos(angle),
                spec.bolt_circle_radius * math.sin(angle),
                0.0,
            ]
        )
        # Pairwise differences: some trimesh releases only accept two meshes per call.
        flange = trimesh.boolean.difference([flange, hole], engine="manifold")

    if not flange.is_watertight:
        raise RuntimeError("Boolean difference produced a non-watertight mesh")
    return flange


def validate_wall_thickness(spec: FlangeSpec, min_wall: float = 3.0) -> Tuple[bool, str]:
    """Check whether the flange satisfies minimum radial wall thickness around bolt holes."""
    if spec.num_bolts == 0:
        return True, "OK"

    inner_clearance = (spec.bolt_circle_radius - spec.bolt_hole_radius) - spec.inner_radius
    outer_clearance = spec.outer_radius - (spec.bolt_circle_radius + spec.bolt_hole_radius)

    problems = []
    if inner_clearance < min_wall:
        problems.append(
            f"inner wall thickness {inner_clearance:.3f} < min_wall {min_wall:.3f}"
        )
    if outer_clearance < min_wall:
        problems.append(
            f"outer wall thickness {outer_clearance:.3f} < min_wall {min_wall:.3f}"
        )
    if problems:
        return False, "; ".join(problems)
    return True, "OK"


def export_stl(mesh: trimesh.Trimesh, output_path: str) -> None:
    mesh.export(output_path)
