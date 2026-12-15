# Code-to-CAD

A project for learning code-based CAD design with Python and
[build123d](https://build123d.readthedocs.io/). Models are configured with JSON
and can be exported as STL or STEP.

## Project structure

```text
config/       JSON parameters for each model
generators/   build123d model generators
geometry/     Shared geometry primitives and patterns
output/       Generated model files
main.py       Application entry point
exporter.py   STL and STEP export
```

The project currently includes `organizer` and `planter` generators. Add a
geometry helper when an operation is genuinely shared between models.

## Requirements

- Python 3.10 or later
- build123d

## Installation

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install build123d
```

## Usage

Generate the default organizer as STL:

```bash
python main.py
```

Choose a model and output format:

```bash
python main.py planter
python main.py organizer --format step
python main.py planter --format step
```

Files are written to `output/` using short names, such as
`output/organizer.stl` or `output/planter.step`.

## Configuration

Edit the corresponding JSON file in `config/`, for example
[config/organizer.json](config/organizer.json) or
[config/planter.json](config/planter.json). You can also provide a custom config:

```bash
python main.py organizer --config path/to/custom.json
```

All dimensions are in millimeters. `geometry/patterns.py` contains divider
placement logic shared by both generators, while `geometry/primitives.py`
provides the shared open-box primitive. Simple operations use build123d
directly instead of adding unnecessary wrappers.
