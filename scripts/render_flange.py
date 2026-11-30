"""Render a flange model to a PNG sheet with top, section and isometric views.

Usage:
    python scripts/render_flange.py [--output renders/flange_views.png] [--dpi 150]
"""
import argparse
import math
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import trimesh  # noqa: E402
from matplotlib.patches import Circle, PathPatch  # noqa: E402
from matplotlib.path import Path  # noqa: E402
from mpl_toolkits.mplot3d.art3d import Poly3DCollection  # noqa: E402

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.flange_generator import FlangeSpec, create_flange  # noqa: E402

FACE_COLOR = "#9db4cc"
EDGE_COLOR = "#1f2d3d"
CENTER_LINE = dict(color="#c0392b", linestyle=(0, (8, 3, 2, 3)), linewidth=0.8)


def _polygon_patch(polygon, **kwargs) -> PathPatch:
    """Convert a shapely polygon (with holes) into a matplotlib patch."""
    vertices, codes = [], []
    for ring in [polygon.exterior, *polygon.interiors]:
        coords = np.asarray(ring.coords)
        vertices.extend(coords)
        codes.extend([Path.MOVETO] + [Path.LINETO] * (len(coords) - 2) + [Path.CLOSEPOLY])
    return PathPatch(Path(vertices, codes), **kwargs)


def _setup_2d(ax, title: str, limit: float) -> None:
    ax.set_title(title, fontsize=12, fontweight="bold")
    ax.set_aspect("equal")
    ax.set_xlim(-limit, limit)
    ax.set_xlabel("X (mm)")
    ax.grid(True, linewidth=0.3, alpha=0.5)


def draw_top_view(ax, mesh: trimesh.Trimesh, spec: FlangeSpec, section_angle: float) -> None:
    """Orthographic projection along -Z (looking down onto the XY plane)."""
    limit = spec.outer_radius * 1.25
    outline = trimesh.path.polygons.projected(mesh, normal=[0, 0, 1])
    polygons = getattr(outline, "geoms", [outline])
    for polygon in polygons:
        ax.add_patch(_polygon_patch(polygon, facecolor=FACE_COLOR, edgecolor=EDGE_COLOR, linewidth=1.2))

    ax.add_patch(Circle((0, 0), spec.bolt_circle_radius, fill=False, **CENTER_LINE))
    for i in range(spec.num_bolts):
        angle = 2.0 * math.pi * i / spec.num_bolts
        cx, cy = spec.bolt_circle_radius * math.cos(angle), spec.bolt_circle_radius * math.sin(angle)
        d = spec.bolt_hole_radius * 1.6
        ax.plot([cx - d, cx + d], [cy, cy], **CENTER_LINE)
        ax.plot([cx, cx], [cy - d, cy + d], **CENTER_LINE)
    ax.plot([-limit * 0.95, limit * 0.95], [0, 0], **CENTER_LINE)
    ax.plot([0, 0], [-limit * 0.95, limit * 0.95], **CENTER_LINE)

    # Section line A-A with viewing-direction arrows.
    ux, uy = math.cos(section_angle), math.sin(section_angle)
    nx, ny = -uy, ux
    end = spec.outer_radius * 1.12
    for sign in (-1, 1):
        px, py = sign * end * ux, sign * end * uy
        ax.plot([px, px - sign * 0.12 * spec.outer_radius * ux], [py, py - sign * 0.12 * spec.outer_radius * uy],
                color="black", linewidth=2.5)
        ax.annotate("", xy=(px - 0.15 * spec.outer_radius * nx, py - 0.15 * spec.outer_radius * ny),
                    xytext=(px, py), arrowprops=dict(arrowstyle="-|>", color="black", lw=1.5))
        ax.text(px + 0.05 * spec.outer_radius * nx, py + 0.05 * spec.outer_radius * ny, "A",
                fontsize=11, fontweight="bold", ha="center", va="center")

    info = (f"OD Ø{2 * spec.outer_radius:g}  ID Ø{2 * spec.inner_radius:g}\n"
            f"PCD Ø{2 * spec.bolt_circle_radius:g}  {spec.num_bolts}× Ø{2 * spec.bolt_hole_radius:g}")
    ax.text(0, -limit * 0.97, info, ha="center", va="bottom", fontsize=9,
            bbox=dict(boxstyle="round", facecolor="white", edgecolor="#999999"))
    _setup_2d(ax, "Top View", limit)
    ax.set_ylim(-limit, limit)
    ax.set_ylabel("Y (mm)")


def draw_section_view(ax, mesh: trimesh.Trimesh, spec: FlangeSpec, section_angle: float) -> None:
    """Cross-section on the vertical plane through the Z axis at ``section_angle``."""
    ux, uy = math.cos(section_angle), math.sin(section_angle)
    normal = np.array([-uy, ux, 0.0])
    section = mesh.section(plane_origin=[0.0, 0.0, 0.0], plane_normal=normal)
    if section is None:
        raise RuntimeError("Section plane does not intersect the mesh")

    # Map world coordinates to (distance along section line, Z).
    to_2d = np.array([
        [ux, uy, 0.0, 0.0],
        [0.0, 0.0, 1.0, 0.0],
        [normal[0], normal[1], 0.0, 0.0],
        [0.0, 0.0, 0.0, 1.0],
    ])
    # trimesh < 4.5 only provides `to_planar`; newer releases deprecate it in favour of `to_2D`.
    flatten = getattr(section, "to_2D", None) or section.to_planar
    planar, _ = flatten(to_2D=to_2d, check=False)
    for polygon in planar.polygons_full:
        ax.add_patch(_polygon_patch(polygon, facecolor="#d6e2ee", edgecolor=EDGE_COLOR, linewidth=1.2,
                                    hatch="///"))

    limit = spec.outer_radius * 1.25
    z_min, z_max = mesh.bounds[:, 2]
    ax.plot([0, 0], [z_min - 0.4 * spec.thickness, z_max + 0.4 * spec.thickness], **CENTER_LINE)
    for r in (-spec.bolt_circle_radius, spec.bolt_circle_radius):
        ax.plot([r, r], [z_min - 0.3 * spec.thickness, z_max + 0.3 * spec.thickness], **CENTER_LINE)
    _setup_2d(ax, "Section A-A", limit)
    margin = max(spec.thickness, spec.outer_radius * 0.25)
    ax.set_ylim(z_min - margin, z_max + margin)
    ax.set_ylabel("Z (mm)")


def draw_isometric_view(ax, mesh: trimesh.Trimesh, spec: FlangeSpec) -> None:
    """Shaded orthographic isometric view with back-face culling."""
    elev, azim = math.degrees(math.atan(1 / math.sqrt(2))), -45.0
    e, a = math.radians(elev), math.radians(azim)
    to_camera = np.array([math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)])
    visible = mesh.face_normals @ to_camera > 1e-6

    light = np.array([0.3, -0.6, 1.0])
    light /= np.linalg.norm(light)
    intensity = 0.35 + 0.65 * np.clip(mesh.face_normals[visible] @ light, 0.0, 1.0)
    base = np.array(matplotlib.colors.to_rgb(FACE_COLOR))
    colors = np.clip(base[None, :] * intensity[:, None], 0, 1)

    triangles = mesh.vertices[mesh.faces[visible]]
    ax.add_collection3d(Poly3DCollection(triangles, facecolors=colors, edgecolors=colors, linewidths=0.3))
    bounds = mesh.bounds
    ax.set_xlim(*bounds[:, 0])
    ax.set_ylim(*bounds[:, 1])
    ax.set_zlim(*bounds[:, 2])
    ax.set_box_aspect(np.ptp(bounds, axis=0), zoom=1.3)
    ax.set_proj_type("ortho")
    ax.view_init(elev=elev, azim=azim)
    ax.set_axis_off()
    ax.set_title("Isometric View", fontsize=12, fontweight="bold")


def render_flange(spec: FlangeSpec, output_path: str, dpi: int = 150) -> str:
    mesh = create_flange(spec)
    section_angle = 0.0  # Passes through the first bolt hole and the Z axis.

    fig = plt.figure(figsize=(16, 9))
    grid = fig.add_gridspec(2, 2, width_ratios=[1, 1.1], height_ratios=[1, 1.6])
    draw_top_view(fig.add_subplot(grid[:, 0]), mesh, spec, section_angle)
    draw_section_view(fig.add_subplot(grid[0, 1]), mesh, spec, section_angle)
    draw_isometric_view(fig.add_subplot(grid[1, 1], projection="3d"), mesh, spec)
    fig.suptitle(
        f"create_flange(FlangeSpec())  —  volume {mesh.volume:,.1f} mm³, watertight: {mesh.is_watertight}",
        fontsize=13,
    )
    fig.tight_layout()

    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    fig.savefig(output_path, dpi=dpi, facecolor="white")
    plt.close(fig)
    return output_path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--output", default="renders/flange_views.png", help="PNG output path")
    parser.add_argument("--dpi", type=int, default=150)
    args = parser.parse_args()
    print(render_flange(FlangeSpec(), args.output, dpi=args.dpi))


if __name__ == "__main__":
    main()
