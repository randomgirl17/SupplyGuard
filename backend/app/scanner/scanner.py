
from pathlib import Path

from app.parsers.detector import discover_dependency_files
from app.parsers.registry import ParserRegistry


class DependencyScanner:
    """
    Scans a project directory, discovers dependency files,
    selects appropriate parsers, and collects dependencies.
    """

    def __init__(self, registry: ParserRegistry):
        self.registry = registry

    def scan(self, project_path: str):

        root = Path(project_path)

        # Step 1: Discover all dependency files.
        discovered_files = discover_dependency_files(str(root))

        dependencies = []
        errors = []
        parsed_files = []

        # Step 2: Process every discovered file.
        for file_info in discovered_files:

            relative_path = file_info["path"]
            file_format = file_info["format"]

            # Convert relative path into an absolute file path.
            full_path = root / relative_path

            # Step 3: Find the appropriate parser.
            try:
                parser = self.registry.get_parser(file_format)

            except ValueError:
                errors.append({
                    "file": relative_path,
                    "reason": (
                        f"No parser registered for format: {file_format}"
                    ),
                })
                continue

            # Step 4: Parse the dependency file.
            result = parser.parse(str(full_path))

            # Step 5: Collect parsed dependencies.
            dependencies.extend(result["dependencies"])

            # Step 6: Attach source file information to errors.
            for error in result["errors"]:
                errors.append({
                    "file": relative_path,
                    **error,
                })

            parsed_files.append(relative_path)

        return {
            "dependencies": dependencies,
            "errors": errors,
            "parsed_files": parsed_files,
        }
