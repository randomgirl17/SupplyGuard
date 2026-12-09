
from pathlib import Path
import re
import yaml

from app.models.dependency import Dependency
from app.parsers.base import ParserResult


class PnpmLockParser:
    # Strict SemVer validation: major.minor.patch,
    # with optional prerelease and build metadata.
    SEMVER_PATTERN = re.compile(
        r"^(0|[1-9]\d*)\."
        r"(0|[1-9]\d*)\."
        r"(0|[1-9]\d*)"
        r"(?:-([0-9A-Za-z.-]+))?"
        r"(?:\+([0-9A-Za-z.-]+))?$"
    )

    LOCKFILE_VERSION_PATTERN = re.compile(r"^9(?:\.\d+)?$")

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
                data = yaml.safe_load(file)

        except yaml.YAMLError as error:
            raise ValueError(
                f"Invalid pnpm-lock.yaml: {error}"
            ) from error

        if not isinstance(data, dict):
            raise ValueError(
                "Invalid pnpm-lock.yaml: expected a YAML object"
            )

        lockfile_version = str(data.get("lockfileVersion", ""))

        if not self.LOCKFILE_VERSION_PATTERN.fullmatch(
            lockfile_version
        ):
            raise ValueError(
                f"Unsupported pnpm lockfile version: {lockfile_version}. "
                "Currently supported: pnpm v9."
            )

        packages = data.get("packages")

        if not isinstance(packages, dict):
            raise ValueError(
                "Invalid pnpm-lock.yaml: packages must be an object"
            )

        for package_key, package_info in packages.items():

            if not isinstance(package_key, str):
                errors.append({
                    "line": 0,
                    "content": str(package_key),
                    "reason": "Invalid package key",
                })
                continue

            if not isinstance(package_info, dict):
                errors.append({
                    "line": 0,
                    "content": package_key,
                    "reason": "Invalid package entry",
                })
                continue

            parsed = self._parse_package_key(package_key)

            if parsed is None:
                errors.append({
                    "line": 0,
                    "content": package_key,
                    "reason": (
                        "Unsupported package key or invalid "
                        "package name/version"
                    ),
                })
                continue

            package_name, version = parsed

            dependencies.append(
                Dependency(
                    name=package_name,
                    ecosystem="npm",
                    version_specifier="",
                    resolved_version=version,
                    source_file=path.name,
                    dependency_path=package_key,
                )
            )

        return {
            "dependencies": dependencies,
            "errors": errors,
        }

    @classmethod
    def _parse_package_key(cls, package_key: str):
        """
        Extract package name and resolved version from a pnpm v9 key.

        Examples:
            express@4.18.2
            @types/node@20.11.5
            express@4.18.2(react@18.2.0)
        """

        key = package_key.lstrip("/")

        if key.startswith("@"):
            match = re.match(
                r"^(@[^/]+/[^@/]+)@(.+)$",
                key
            )
        else:
            match = re.match(
                r"^([^@/]+)@(.+)$",
                key
            )

        if not match:
            return None

        package_name = match.group(1)
        version = match.group(2)

        # Remove peer dependency context from the version.
        # Example: 4.18.2(react@18.2.0) -> 4.18.2
        version = version.split("(", 1)[0]

        if not cls.SEMVER_PATTERN.fullmatch(version):
            return None

        return package_name, version
