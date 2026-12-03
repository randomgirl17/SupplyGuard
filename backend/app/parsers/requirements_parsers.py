
from pathlib import Path
from packaging.requirements import Requirement, InvalidRequirement


def parse_requirements_file(file_path: str):
    """
    Parse a Python requirements.txt file.

    Returns:
        A dictionary containing successfully parsed dependencies
        and lines that could not be parsed.
    """

    dependencies = []
    errors = []

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"Requirements file not found: {file_path}")

    with path.open("r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):

            line = line.strip()

            # Ignore empty lines and comments.
            if not line or line.startswith("#"):
                continue

            try:
                requirement = Requirement(line)

                dependencies.append({
                    "name": requirement.name,
                    "version_specifier": str(requirement.specifier),
                    "extras": list(requirement.extras),
                    "marker": str(requirement.marker) if requirement.marker else None,
                    "url": requirement.url,
                })

            except InvalidRequirement:
                errors.append({
                    "line": line_number,
                    "content": line,
                    "reason": "Unsupported or invalid requirement syntax",
                })

    return {
        "dependencies": dependencies,
        "errors": errors,
    }
