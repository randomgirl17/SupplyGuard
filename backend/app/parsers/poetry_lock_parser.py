
import tomllib
from pathlib import Path

from app.models.dependency import Dependency
from app.parsers.base import ParserResult


class PoetryLockParser:

    def parse(self, file_path: str) -> ParserResult:

        dependencies = []
        errors = []

        # Step 1: Read and parse the TOML file
        path = Path(file_path)

        try:
            with path.open("rb") as file:
                data = tomllib.load(file)

        except (OSError, tomllib.TOMLDecodeError) as error:
            return {
                "dependencies": [],
                "errors": [
                    {
                        "line": 0,
                        "content": path.name,
                        "reason": str(error)
                    }
                ]
            }

        # Step 2: Extract package entries
        packages = data.get("package", [])

        if not isinstance(packages, list):
            return {
                "dependencies": [],
                "errors": [
                    {
                        "line": 0,
                        "content": path.name,
                        "reason": "Invalid Poetry lockfile: package must be a list"
                    }
                ]
            }

        # Step 3: Process every package
        for package in packages:

            if not isinstance(package, dict):
                errors.append({
                    "line": 0,
                    "content": str(package),
                    "reason": "Invalid package entry"
                })
                continue

            name = package.get("name")
            version = package.get("version")

            # Step 4: Validate required fields
            if not isinstance(name, str) or not name.strip():
                errors.append({
                    "line": 0,
                    "content": str(package),
                    "reason": "Package name is missing or invalid"
                })
                continue

            if not isinstance(version, str) or not version.strip():
                errors.append({
                    "line": 0,
                    "content": str(package),
                    "reason": "Package version is missing or invalid"
                })
                continue

            # Step 5: Create normalized Dependency object
            dependency = Dependency(
                name=name,
                ecosystem="PyPI",
                version_specifier="",
                resolved_version=version,
                source_file=path.name
            )

            dependencies.append(dependency)

        # Step 6: Return parser results
        return {
            "dependencies": dependencies,
            "errors": errors
        }
