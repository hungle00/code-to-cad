
from dataclasses import dataclass
from pathlib import Path

from build123d import (
    Box,
    BuildPart,
    Cylinder,
    Locations,
    Mode,
    export_stl,
)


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
        raise ValueError("Số ngăn phải >= 1")
    if p.wall_thickness <= 0:
        raise ValueError("Độ dày thành phải > 0")
    if p.width <= 2 * p.wall_thickness or p.depth <= 2 * p.wall_thickness:
        raise ValueError("Kích thước hộp phải lớn hơn hai lần độ dày thành")
    if p.height <= p.wall_thickness:
        raise ValueError("Chiều cao phải lớn hơn độ dày đáy")
    if p.drain_radius <= 0:
        raise ValueError("Bán kính lỗ thoát nước phải > 0")
    if p.drain_holes_per_compartment < 1:
        raise ValueError("Mỗi ngăn phải có ít nhất 1 lỗ thoát nước")

    compartment_width = (
        p.width - 2 * p.wall_thickness
        - (p.compartments - 1) * p.wall_thickness
    ) / p.compartments

    if compartment_width <= 2 * p.drain_radius:
        raise ValueError(
            "Ngăn quá hẹp cho kích thước lỗ thoát nước "
            f"(chiều rộng ngăn: {compartment_width:.2f} mm)"
        )

    inner_depth = p.depth - 2 * p.wall_thickness
    if inner_depth < 2 * p.drain_radius:
        raise ValueError("Chiều sâu lòng khay không đủ cho lỗ thoát nước")
    if (
        p.drain_holes_per_compartment > 1
        and (inner_depth - 2 * p.drain_radius)
        / (p.drain_holes_per_compartment - 1)
        < 2 * p.drain_radius
    ):
        raise ValueError("Các lỗ thoát nước quá dày và sẽ chồng lấn")


def build_planter(p: PlanterParams):
    validate_params(p)

    inner_width = p.width - 2 * p.wall_thickness
    compartment_width = (
        inner_width - (p.compartments - 1) * p.wall_thickness
    ) / p.compartments

    with BuildPart() as model:
        # 1. Đáy hộp
        with Locations((0, 0, p.wall_thickness / 2)):
            Box(p.width, p.depth, p.wall_thickness)

        # 2. Thành ngoài trái/phải
        for x in (
            -p.width / 2 + p.wall_thickness / 2,
            p.width / 2 - p.wall_thickness / 2,
        ):
            with Locations((x, 0, p.height / 2)):
                Box(p.wall_thickness, p.depth, p.height)

        # 3. Thành ngoài trước/sau
        for y in (
            -p.depth / 2 + p.wall_thickness / 2,
            p.depth / 2 - p.wall_thickness / 2,
        ):
            with Locations((0, y, p.height / 2)):
                Box(p.width, p.wall_thickness, p.height)

        # 4. Vách ngăn theo trục X
        for i in range(1, p.compartments):
            x = (
                -p.width / 2
                + p.wall_thickness
                + i * compartment_width
                + (i - 0.5) * p.wall_thickness
            )
            with Locations((x, 0, p.height / 2)):
                Box(
                    p.wall_thickness,
                    p.depth - 2 * p.wall_thickness,
                    p.height,
                )

        # 5. Khoét lỗ thoát nước trên đáy
        for i in range(p.compartments):
            center_x = (
                -p.width / 2
                + p.wall_thickness
                + i * (compartment_width + p.wall_thickness)
                + compartment_width / 2
            )

            for j in range(p.drain_holes_per_compartment):
                if p.drain_holes_per_compartment == 1:
                    y = 0.0
                else:
                    first_hole_y = -(
                        p.depth / 2 - p.wall_thickness - p.drain_radius
                    )
                    hole_spacing = (
                        p.depth - 2 * p.wall_thickness - 2 * p.drain_radius
                    ) / (p.drain_holes_per_compartment - 1)
                    y = first_hole_y + j * hole_spacing

                with Locations((center_x, y, p.wall_thickness / 2)):
                    Cylinder(
                        p.drain_radius,
                        p.wall_thickness + 2,
                        mode=Mode.SUBTRACT,
                    )

    return model.part


def main():
    output_dir = Path("output")
    output_dir.mkdir(exist_ok=True)

    params = PlanterParams()
    model = build_planter(params)

    if not model.is_valid:
        raise RuntimeError("Geometry được tạo ra không hợp lệ")

    filename = (
        f"planter_{int(params.width)}x{int(params.depth)}x{int(params.height)}"
        f"_{params.compartments}.stl"
    )
    out_path = output_dir / filename

    export_stl(model, str(out_path), tolerance=0.05, angular_tolerance=0.1)
    compartment_width = (
        params.width - 2 * params.wall_thickness
        - (params.compartments - 1) * params.wall_thickness
    ) / params.compartments

    print(f"Đã xuất file thành công: {out_path.resolve()}")
    print(
        f"Kích thước: {params.width:g} x {params.depth:g} x "
        f"{params.height:g} mm"
    )
    print(f"Số ngăn: {params.compartments}")
    print(f"Chiều rộng mỗi ngăn: {compartment_width:.2f} mm")


if __name__ == "__main__":
    main()
