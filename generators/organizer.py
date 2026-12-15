from dataclasses import dataclass

from build123d import Align, Box, BuildPart, Locations, Part, add

from geometry.patterns import divider_centers
from geometry.primitives import open_box


@dataclass
class OrganizerParams:
    width: float = 120.0
    depth: float = 80.0
    height: float = 40.0
    wall_thickness: float = 2.0
    bottom_thickness: float = 2.0
    cols: int = 3
    rows: int = 2
    corner_radius: float = 4.0


def validate_params(p: OrganizerParams) -> None:
    if p.cols < 1 or p.rows < 1:
        raise ValueError("At least one row and column is required")
    if p.width <= 0 or p.depth <= 0 or p.height <= 0:
        raise ValueError("Box dimensions must be greater than zero")
    if p.wall_thickness <= 0:
        raise ValueError("Wall thickness must be greater than zero")
    if p.bottom_thickness <= 0 or p.bottom_thickness >= p.height:
        raise ValueError("Bottom thickness must be positive and less than the height")
    if p.corner_radius < 0:
        raise ValueError("Corner radius must be non-negative")

    min_width = (p.cols + 1) * p.wall_thickness + p.cols * 5.0
    min_depth = (p.rows + 1) * p.wall_thickness + p.rows * 5.0
    if p.width < min_width or p.depth < min_depth:
        raise ValueError(
            "Box dimensions are too small for the wall thickness and compartment "
            f"count. Minimum required: {min_width} x {min_depth} mm."
        )
    if p.corner_radius >= min(p.width, p.depth) / 2:
        raise ValueError("Corner radius is too large for the box dimensions")


def build_organizer(p: OrganizerParams) -> Part:
    validate_params(p)

    inner_width = p.width - 2 * p.wall_thickness
    inner_depth = p.depth - 2 * p.wall_thickness
    inner_height = p.height - p.bottom_thickness

    with BuildPart() as part:
        add(
            open_box(
                p.width,
                p.depth,
                p.height,
                p.wall_thickness,
                p.bottom_thickness,
                p.corner_radius,
            )
        )

        x_positions = divider_centers(
            inner_width, p.cols, p.wall_thickness
        )
        if x_positions:
            with Locations([(x, 0, p.bottom_thickness) for x in x_positions]):
                Box(
                    p.wall_thickness,
                    inner_depth,
                    inner_height,
                    align=(Align.CENTER, Align.CENTER, Align.MIN),
                )

        y_positions = divider_centers(
            inner_depth, p.rows, p.wall_thickness
        )
        if y_positions:
            with Locations([(0, y, p.bottom_thickness) for y in y_positions]):
                Box(
                    inner_width,
                    p.wall_thickness,
                    inner_height,
                    align=(Align.CENTER, Align.CENTER, Align.MIN),
                )

    return part.part
