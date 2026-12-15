from pathlib import Path
from typing import Literal

from build123d import Shape, export_step, export_stl


class Exporter:
    def export(
        self,
        model: Shape,
        path: Path,
        file_format: Literal["stl", "step"],
    ) -> bool:
        if file_format == "stl":
            return export_stl(
                model,
                str(path),
                tolerance=0.05,
                angular_tolerance=0.1,
            )
        if file_format == "step":
            return export_step(model, str(path))
        raise ValueError(f"Unsupported export format: {file_format}")
