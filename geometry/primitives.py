from build123d import Align, Axis, Box, BuildPart, Locations, Mode, Part, fillet


def open_box(
    width: float,
    depth: float,
    height: float,
    wall_thickness: float,
    bottom_thickness: float,
    corner_radius: float = 0.0,
) -> Part:
    with BuildPart() as box:
        Box(
            width,
            depth,
            height,
            align=(Align.CENTER, Align.CENTER, Align.MIN),
        )

        if corner_radius > 0:
            fillet(box.edges().filter_by(Axis.Z), radius=corner_radius)

        with Locations((0, 0, bottom_thickness)):
            Box(
                width - 2 * wall_thickness,
                depth - 2 * wall_thickness,
                height - bottom_thickness,
                align=(Align.CENTER, Align.CENTER, Align.MIN),
                mode=Mode.SUBTRACT,
            )

    return box.part
