import argparse
import json
from dataclasses import fields
from pathlib import Path
from typing import TypeVar

from build123d import Shape

from exporter import Exporter
from generators.organizer import OrganizerParams, build_organizer
from generators.planter import PlanterParams, build_planter


ROOT_DIR = Path(__file__).resolve().parent
PARAM_TYPES = {
    "organizer": OrganizerParams,
    "planter": PlanterParams,
}
GENERATORS = {
    "organizer": build_organizer,
    "planter": build_planter,
}
T = TypeVar("T")


def load_config(path: Path, params_type: type[T]) -> T:
    with path.open(encoding="utf-8") as config_file:
        data = json.load(config_file)

    if not isinstance(data, dict):
        raise ValueError(f"Config must be a JSON object: {path}")

    allowed_fields = {field.name for field in fields(params_type)}
    unknown_fields = data.keys() - allowed_fields
    if unknown_fields:
        names = ", ".join(sorted(unknown_fields))
        raise ValueError(f"Unsupported parameters in {path}: {names}")

    return params_type(**data)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate a parametric CAD model with build123d."
    )
    parser.add_argument(
        "model",
        nargs="?",
        choices=PARAM_TYPES,
        default="organizer",
        help="Model to generate (default: organizer).",
    )
    parser.add_argument(
        "--config",
        type=Path,
        help="Path to a JSON config (default: config/<model>.json).",
    )
    parser.add_argument(
        "--format",
        choices=("stl", "step"),
        default="stl",
        help="Output file format (default: stl).",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    config_path = args.config or ROOT_DIR / "config" / f"{args.model}.json"
    params = load_config(config_path, PARAM_TYPES[args.model])
    model: Shape = GENERATORS[args.model](params)

    if not model.is_valid:
        raise RuntimeError(f"Generated geometry for '{args.model}' is invalid")

    output_dir = ROOT_DIR / "output"
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / f"{args.model}.{args.format}"
    exporter = Exporter()

    if not exporter.export(model, output_path, args.format):
        raise RuntimeError(f"Failed to export model to {output_path}")

    print(f"Exported successfully: {output_path}")


if __name__ == "__main__":
    main()
