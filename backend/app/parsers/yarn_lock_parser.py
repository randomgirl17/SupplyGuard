
from pathlib import Path
import csv
import re

from app.models.dependency import Dependency
from app.parsers.base import ParserResult


class YarnLockParser:

    SEMVER_PATTERN = re.compile(
        r"^(0|[1-9]\d*)\."
        r"(0|[1-9]\d*)\."
        r"(0|[1-9]\d*)"
        r"(?:-([0-9A-Za-z.-]+))?"
        r"(?:\+([0-9A-Za-z.-]+))?$"
    )

    VERSION_PATTERN = re.compile(
        r'^\s+version\s+(?:"([^"]+)"|\'([^\']+)\'|(\S+))\s*$'
    )

    def parse(self, file_path: str) -> ParserResult:
        path = Path(file_path)

        if not path.exists():
            raise FileNotFoundError(
                f"Lockfile not found: {file_path}"
            )

        dependencies = []
        errors = []

        current_header = None
        current_version = None
        current_line = 0
        invalid_version_line = False

        def save_entry():
            nonlocal current_header
            nonlocal current_version
            nonlocal current_line
            nonlocal invalid_version_line

            if current_header is None:
                return

            if invalid_version_line or current_version is None:
                errors.append({
                    "line": current_line,
                    "content": current_header,
                    "reason": "Missing or invalid resolved version",
                })
                return

            if not self.SEMVER_PATTERN.fullmatch(current_version):
                errors.append({
                    "line": current_line,
                    "content": current_header,
                    "reason": (
                        f"Invalid resolved version: {current_version}"
                    ),
                })
                return

            try:
                selectors = next(
                    csv.reader(
                        [current_header],
                        skipinitialspace=True,
                        strict=True
                    )
                )
            except csv.Error:
                errors.append({
                    "line": current_line,
                    "content": current_header,
                    "reason": "Invalid Yarn package selectors",
                })
                return

            if not selectors:
                errors.append({
                    "line": current_line,
                    "content": current_header,
                    "reason": "Empty package selectors",
                })
                return

            package_name = self._extract_package_name(
                selectors[0].strip()
            )

            if package_name is None:
                errors.append({
                    "line": current_line,
                    "content": current_header,
                    "reason": "Unable to extract package name",
                })
                return

            dependencies.append(
                Dependency(
                    name=package_name,
                    ecosystem="npm",
                    version_specifier="",
                    resolved_version=current_version,
                    source_file=path.name,
                    dependency_path=current_header,
                )
            )

        try:
            with path.open("r", encoding="utf-8") as file:
                for line_number, line in enumerate(file, start=1):

                    stripped = line.strip()

                    if not stripped or stripped.startswith("#"):
                        continue

                    # Yarn Berry uses a different lockfile format.
                    if stripped.startswith("__metadata:"):
                        raise ValueError(
                            "Yarn Berry lockfiles are not supported yet. "
                            "Currently supported: Yarn Classic v1."
                        )

                    # A non-indented line ending in ':' starts
                    # a new package entry.
                    if not line[0].isspace() and stripped.endswith(":"):
                        save_entry()

                        current_header = stripped[:-1]
                        current_version = None
                        current_line = line_number
                        invalid_version_line = False
                        continue

                    # Extract the resolved version from an entry.
                    if current_header is not None:
                        if stripped.startswith("version "):
                            match = self.VERSION_PATTERN.match(line)

                            if match:
                                current_version = next(
                                    group for group in match.groups()
                                    if group is not None
                                )
                            else:
                                invalid_version_line = True

                save_entry()

        except UnicodeDecodeError as error:
            raise ValueError(
                f"Unable to decode yarn.lock: {error}"
            ) from error

        return {
            "dependencies": dependencies,
            "errors": errors,
        }

    @staticmethod
    def _extract_package_name(selector: str):
        """
        Extract package name from a Yarn v1 selector.

        Examples:
            lodash@^4.17.20 -> lodash
            @babel/core@^7.0.0 -> @babel/core
            react@^18.0.0 -> react
        """

        if not selector:
            return None

        if selector.startswith("@"):
            slash_index = selector.find("/")

            if slash_index == -1:
                return None

            separator_index = selector.find("@", slash_index + 1)

        else:
            separator_index = selector.find("@")

        if separator_index <= 0:
            return None

        package_name = selector[:separator_index]

        return package_name if package_name else None
