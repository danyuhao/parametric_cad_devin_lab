from src.flange_generator import FlangeSpec
from scripts.render_flange import render_flange


def test_render_flange_writes_png(tmp_path):
    output = tmp_path / "flange.png"
    render_flange(FlangeSpec(), str(output), dpi=50)
    assert output.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"
