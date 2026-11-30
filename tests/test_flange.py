import math
import pytest
from src.flange_generator import FlangeSpec, create_solid_ring, create_flange, validate_wall_thickness


def test_solid_ring_volume():
    spec = FlangeSpec(outer_radius=50.0, inner_radius=20.0, thickness=10.0)
    mesh = create_solid_ring(spec)
    expected = math.pi * (50.0**2 - 20.0**2) * 10.0
    assert mesh.is_watertight
    assert abs(mesh.volume - expected) / expected < 0.02


def test_invalid_spec_raises():
    with pytest.raises(ValueError):
        create_solid_ring(FlangeSpec(outer_radius=20.0, inner_radius=25.0))


def test_flange_bolt_holes_volume():
    spec = FlangeSpec(
        outer_radius=50.0,
        inner_radius=20.0,
        thickness=10.0,
        bolt_circle_radius=35.0,
        bolt_hole_radius=4.0,
        num_bolts=6,
    )
    mesh = create_flange(spec)
    expected_ring = math.pi * (50.0**2 - 20.0**2) * 10.0
    expected_holes = 6 * math.pi * (4.0**2) * 10.0
    expected_vol = expected_ring - expected_holes

    assert mesh.is_watertight
    assert abs(mesh.volume - expected_vol) / expected_vol < 0.03


def test_wall_thickness_validation():
    good_spec = FlangeSpec(outer_radius=50.0, inner_radius=20.0, bolt_circle_radius=35.0, bolt_hole_radius=4.0)
    ok, _ = validate_wall_thickness(good_spec, min_wall=3.0)
    assert ok is True

    bad_spec = FlangeSpec(outer_radius=50.0, inner_radius=20.0, bolt_circle_radius=23.0, bolt_hole_radius=4.0)
    ok_bad, msg = validate_wall_thickness(bad_spec, min_wall=3.0)
    assert ok_bad is False
    assert len(msg) > 0
