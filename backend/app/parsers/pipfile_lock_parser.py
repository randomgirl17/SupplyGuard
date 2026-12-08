
import json
from pathlib import Path

from app.models.dependency import Dependency
from app.parsers.base import ParserResult


class PipfileLockParser:
    def parse(self, file_path: str) -> ParserResult:
        dependencies = []
        errors = []
        path = Path(file_path)

        try:
            with path.open("r", encoding="utf-8") as file:
                data = json.load(file)

        except (OSError, json.JSONDecodeError) as error:
            return {
                "dependencies": [],
                "errors": [{
                    "line": 0,
                    "content": path.name,
                    "reason": str(error)
                }]
            }

        if not isinstance(data, dict):
            return {
                "dependencies": [],
                "errors": [{
                    "line": 0,
                    "content": path.name,
                    "reason": "Invalid Pipfile.lock: expected a JSON object"
                }]
            }

        for section in ("default", "develop"):
            packages = data.get(section, {})

            if not isinstance(packages, dict):
                errors.append({
                    "line": 0,
                    "content": section,
                    "reason": f"Invalid {section} section"
                })
                continue

            for name, details in packages.items():
                if not isinstance(details, dict):
                    errors.append({
                        "line": 0,
                        "content": str(name),
                        "reason": "Invalid package entry"
                    })
                    continue

                version = details.get("version", "")

                if not isinstance(version, str) or not version:
                    errors.append({
                        "line": 0,
                        "content": str(name),
                        "reason": "Package version is missing or invalid"
                    })
                    continue

                resolved_version = version.lstrip("=")

                dependencies.append(
                    Dependency(
                        name=name,
                        ecosystem="PyPI",
                        version_specifier="",
                        resolved_version=resolved_version,
                        source_file=path.name
                    )
                )

        return {
            "dependencies": dependencies,
            "errors": errors
        }
