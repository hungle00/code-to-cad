def divider_centers(
    total_length: float,
    count: int,
    divider_thickness: float,
) -> tuple[float, ...]:
    """Return centered coordinates for equally spaced compartment dividers."""
    cell_width = (total_length - (count - 1) * divider_thickness) / count
    return tuple(
        -total_length / 2
        + index * cell_width
        + (index - 0.5) * divider_thickness
        for index in range(1, count)
    )
