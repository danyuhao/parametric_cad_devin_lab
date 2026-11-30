# Parametric 3D Part Generator (Devin AI Benchmark Lab)

A lightweight Python parametric 3D CAD part generator built for testing autonomous coding agents (like Devin AI) on geometry math, engineering constraints, and automated `pytest` verification.

## Quick Start
```bash
pip install -r requirements.txt
pytest -v
```

## Project Structure
- `src/flange_generator.py`: Parametric flange generator and geometry constraint validator.
- `tests/test_flange.py`: Unit tests checking dimensions, bounding boxes, volume, and wall thickness.
- `DEVIN_PROMPT.md`: Ready-to-use task prompt for Devin AI.

## Rendering
Render `create_flange(FlangeSpec())` to a PNG sheet with a top view, section A-A and an isometric view:
```bash
python scripts/render_flange.py --output renders/flange_views.png
```
