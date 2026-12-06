
import json
from pathlib import Path

from app.models.dependency import Dependency
from app.parsers.base import ParserResult


class NpmParser:
    """
    Parser for JavaScript package.json files.
    """

    def parse(self, file_path: str) -> ParserResult:

        dependencies = []
        errors = []

        path = Path(file_path)

        if not path.exists():
            raise FileNotFoundError(
                f"Package file not found: {file_path}"
            )

        try:
            with path.open("r", encoding="utf-8") as file:
                data = json.load(file)

        except json.JSONDecodeError as error:
            raise ValueError(
                f"Invalid JSON in {file_path}: {error}"
            ) from error

        dependency_sections = [
            "dependencies",
            "devDependencies",
            "optionalDependencies",
            "peerDependencies",
        ]

        for section in dependency_sections:

            packages = data.get(section, {})

            if not isinstance(packages, dict):
                errors.append({
                    "line": 0,
                    "content": section,
                    "reason": "Dependency section must be a JSON object",
                })
                continue

            for package_name, version in packages.items():

                if not isinstance(version, str) or not version.strip():
                    errors.append({
                        "line": 0,
                        "content": f"{package_name}: {version}",
                        "reason": "Invalid dependency version",
                    })
                    continue

                dependency = Dependency(
                    name=package_name,
                    ecosystem="npm",
                    version_specifier=version,
                    resolved_version=None,
                    source_file=path.name,
                )

                dependencies.append(dependency)

        return {
            "dependencies": dependencies,
            "errors": errors,
        }
