
import json
from pathlib import Path

from app.models.dependency import Dependency
from app.parsers.base import ParserResult


class NpmLockParser:
    def parse(self, file_path: str) -> ParserResult:
        dependencies = []
        errors = []

        path = Path(file_path)

        if not path.exists():
            raise FileNotFoundError(
                f"Lockfile not found: {file_path}"
            )

        try:
            with path.open("r", encoding="utf-8") as file:
                data = json.load(file)
        except json.JSONDecodeError as error:
            raise ValueError(
                f"Invalid package-lock.json: {error}"
            ) from error

        lockfile_version = data.get("lockfileVersion")

        if lockfile_version not in (2, 3):
            raise ValueError(
                f"Unsupported package-lock version: {lockfile_version}"
            )

        packages = data.get("packages")

        if not isinstance(packages, dict):
            raise ValueError(
                "Invalid package-lock.json: missing packages object"
            )

        for package_path, package_info in packages.items():

            # Skip the root project entry.
            if package_path == "":
                continue

            if not isinstance(package_info, dict):
                errors.append({
                    "line": 0,
                    "content": package_path,
                    "reason": "Invalid package entry",
                })
                continue

            # Skip symbolic links and workspace links for now.
            if package_info.get("link") is True:
                continue

            version = package_info.get("version")

            if not isinstance(version, str) or not version.strip():
                errors.append({
                    "line": 0,
                    "content": package_path,
                    "reason": "Missing or invalid resolved version",
                })
                continue

            # Extract the package name from its node_modules path.
            package_name = package_path.rsplit(
                "node_modules/", 1
            )[-1]

            parts = package_name.split("/")

            # Scoped packages have names such as @types/node.
            if parts[0].startswith("@") and len(parts) >= 2:
                package_name = "/".join(parts[:2])
            else:
                package_name = parts[0]

            dependency = Dependency(
                name=package_name,
                ecosystem="npm",
                version_specifier="",
                resolved_version=version,
                source_file=path.name,
                dependency_path=package_path,
            )

            dependencies.append(dependency)

        return {
            "dependencies": dependencies,
            "errors": errors,
        }
