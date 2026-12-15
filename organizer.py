from dataclasses import dataclass
from pathlib import Path
from build123d import (
    Align,
    Axis,
    Box,
    BuildPart,
    Locations,
    Mode,
    export_stl,
    fillet,
)


@dataclass
class OrganizerParams:
    width: float = 120.0         # Chiều rộng tổng (X) - mm
    depth: float = 80.0          # Chiều sâu tổng (Y) - mm
    height: float = 40.0         # Chiều cao tổng (Z) - mm
    wall_thickness: float = 2.0  # Độ dày thành và vách ngăn - mm
    bottom_thickness: float = 2.0
    cols: int = 3                # Số ngăn theo chiều ngang (X)
    rows: int = 2                # Số ngăn theo chiều dọc (Y)
    corner_radius: float = 4.0   # Bo góc ngoài cho đẹp và dễ in


def validate_params(p: OrganizerParams) -> None:
    if p.cols < 1 or p.rows < 1:
        raise ValueError("Số hàng và cột phải >= 1")
    if p.width <= 0 or p.depth <= 0 or p.height <= 0:
        raise ValueError("Kích thước hộp phải > 0")
    if p.wall_thickness <= 0:
        raise ValueError("Độ dày thành phải > 0")
    if p.bottom_thickness <= 0 or p.bottom_thickness >= p.height:
        raise ValueError("Độ dày đáy phải > 0 và nhỏ hơn chiều cao")
    if p.corner_radius < 0:
        raise ValueError("corner_radius phải >= 0")

    min_width = (p.cols + 1) * p.wall_thickness + p.cols * 5.0
    min_depth = (p.rows + 1) * p.wall_thickness + p.rows * 5.0

    if p.width < min_width or p.depth < min_depth:
        raise ValueError(
            f"Kích thước quá nhỏ so với độ dày thành và số ngăn. "
            f"Tối thiểu cần ({min_width}x{min_depth}mm)."
        )
    if p.corner_radius >= min(p.width, p.depth) / 2:
        raise ValueError("corner_radius quá lớn so với kích thước hộp.")


def build_organizer(p: OrganizerParams):
    validate_params(p)

    with BuildPart() as part:
        # 1. Tạo khối hộp đặc bên ngoài (đặt đáy nằm trên mặt phẳng Z=0)
        Box(
            p.width,
            p.depth,
            p.height,
            align=(Align.CENTER, Align.CENTER, Align.MIN),
        )

        # 2. Bo tròn 4 cạnh đứng bên ngoài (nếu có)
        if p.corner_radius > 0:
            vertical_edges = part.edges().filter_by(Axis.Z)
            fillet(vertical_edges, radius=p.corner_radius)

        # 3. Khoét rỗng lòng hộp để tạo thành bao ngoài và đáy
        inner_width = p.width - 2 * p.wall_thickness
        inner_depth = p.depth - 2 * p.wall_thickness
        inner_height = p.height - p.bottom_thickness

        with Locations((0, 0, p.bottom_thickness)):
            Box(
                inner_width,
                inner_depth,
                inner_height,
                align=(Align.CENTER, Align.CENTER, Align.MIN),
                mode=Mode.SUBTRACT,
            )

        # 4. Tự động tính toán và dựng vách ngăn dọc (chia cột theo trục X)
        if p.cols > 1:
            # Khoảng cách lọt lòng mỗi ngăn theo trục X
            cell_w = (inner_width - (p.cols - 1) * p.wall_thickness) / p.cols
            start_x = -inner_width / 2
            
            x_positions = [
                start_x
                + i * cell_w
                + (i - 0.5) * p.wall_thickness
                for i in range(1, p.cols)
            ]

            with Locations([(x, 0, p.bottom_thickness) for x in x_positions]):
                Box(
                    p.wall_thickness,
                    inner_depth,
                    inner_height,
                    align=(Align.CENTER, Align.CENTER, Align.MIN),
                )

        # 5. Tự động tính toán và dựng vách ngăn ngang (chia hàng theo trục Y)
        if p.rows > 1:
            cell_d = (inner_depth - (p.rows - 1) * p.wall_thickness) / p.rows
            start_y = -inner_depth / 2
            
            y_positions = [
                start_y
                + j * cell_d
                + (j - 0.5) * p.wall_thickness
                for j in range(1, p.rows)
            ]

            with Locations([(0, y, p.bottom_thickness) for y in y_positions]):
                Box(
                    inner_width,
                    p.wall_thickness,
                    inner_height,
                    align=(Align.CENTER, Align.CENTER, Align.MIN),
                )

    return part.part


def main():
    output_dir = Path("output")
    output_dir.mkdir(exist_ok=True)

    params = OrganizerParams(
        width=150.0,
        depth=90.0,
        height=45.0,
        wall_thickness=2.0,
        cols=4,
        rows=2,
        corner_radius=5.0,
    )

    model = build_organizer(params)

    if not model.is_valid:
        raise RuntimeError("Geometry được tạo ra không hợp lệ")

    filename = (
        f"organizer_{int(params.width)}x{int(params.depth)}x{int(params.height)}"
        f"_{params.cols}x{params.rows}.stl"
    )
    out_path = output_dir / filename

    # tolerance & angular_tolerance kiểm soát độ mịn của lưới tam giác (mesh) khi xuất STL
    export_stl(model, str(out_path), tolerance=0.05, angular_tolerance=0.1)
    print(f"Đã xuất file thành công: {out_path.resolve()}")


if __name__ == "__main__":
    main()
