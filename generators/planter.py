from dataclasses import dataclass

from build123d import Box, BuildPart, Cylinder, Locations, Mode, Part, add

from geometry.patterns import divider_centers
from geometry.primitives import open_box


@dataclass
class PlanterParams:
    width: float = 120.0
    depth: float = 80.0
    height: float = 35.0
    wall_thickness: float = 2.0
    compartments: int = 3
    drain_radius: float = 2.5
    drain_holes_per_compartment: int = 2


def validate_params(p: PlanterParams) -> None:
    if p.compartments < 1:
        raise ValueError("At least one compartment is required")
    if p.wall_thickness <= 0:
        raise ValueError("Wall thickness must be greater than zero")
    if p.width <= 2 * p.wall_thickness or p.depth <= 2 * p.wall_thickness:
        raise ValueError("Width and depth must exceed twice the wall thickness")
    if p.height <= p.wall_thickness:
        raise ValueError("Height must be greater than the bottom thickness")
    if p.drain_radius <= 0:
        raise ValueError("Drain hole radius must be greater than zero")
    if p.drain_holes_per_compartment < 1:
        raise ValueError("Each compartment must have at least one drain hole")

    inner_width = p.width - 2 * p.wall_thickness
    compartment_width = (
        inner_width - (p.compartments - 1) * p.wall_thickness
    ) / p.compartments
    if compartment_width <= 2 * p.drain_radius:
        raise ValueError(
            "Compartments are too narrow for the drain hole size "
            f"(compartment width: {compartment_width:.2f} mm)"
        )

    inner_depth = p.depth - 2 * p.wall_thickness
    if inner_depth < 2 * p.drain_radius:
        raise ValueError("The tray interior is not deep enough for the drain holes")
    if (
        p.drain_holes_per_compartment > 1
        and (inner_depth - 2 * p.drain_radius)
        / (p.drain_holes_per_compartment - 1)
        < 2 * p.drain_radius
    ):
        raise ValueError("Drain holes are too close together and would overlap")


def build_planter(p: PlanterParams) -> Part:
    validate_params(p)

    inner_width = p.width - 2 * p.wall_thickness
    compartment_width = (
        inner_width - (p.compartments - 1) * p.wall_thickness
    ) / p.compartments
    inner_depth = p.depth - 2 * p.wall_thickness

    with BuildPart() as model:
        add(
            open_box(
                p.width,
                p.depth,
                p.height,
                p.wall_thickness,
                p.wall_thickness,
            )
        )

        x_positions = divider_centers(
            inner_width, p.compartments, p.wall_thickness
        )
        if x_positions:
            with Locations([(x, 0, p.height / 2) for x in x_positions]):
                Box(
                    p.wall_thickness,
                    inner_depth,
                    p.height,
                )

        first_hole_y = -(p.depth / 2 - p.wall_thickness - p.drain_radius)
        if p.drain_holes_per_compartment == 1:
            hole_positions_y = (0.0,)
        else:
            hole_spacing = (
                inner_depth - 2 * p.drain_radius
            ) / (p.drain_holes_per_compartment - 1)
            hole_positions_y = tuple(
                first_hole_y + index * hole_spacing
                for index in range(p.drain_holes_per_compartment)
            )

        for index in range(p.compartments):
            center_x = (
                -p.width / 2
                + p.wall_thickness
                + index * (compartment_width + p.wall_thickness)
                + compartment_width / 2
            )
            for y in hole_positions_y:
                with Locations((center_x, y, p.wall_thickness / 2)):
                    Cylinder(
                        p.drain_radius,
                        p.wall_thickness + 2,
                        mode=Mode.SUBTRACT,
                    )

    return model.part
