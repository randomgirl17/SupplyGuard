
from pathlib import Path

from app.parsers.detector import discover_dependency_files
from app.parsers.registry import ParserRegistry
from app.scanner.reconciler import DependencyReconciler


class DependencyScanner:
    """
    Scans a project directory, discovers dependency files,
    selects appropriate parsers, and collects dependencies.
    """

    def __init__(self, registry: ParserRegistry):
        self.registry = registry
        self.reconciler = DependencyReconciler()

    def scan(self, project_path: str):

        root = Path(project_path)

        # Step 1: Discover all dependency files.
        discovered_files = discover_dependency_files(str(root))

        errors = []
        parsed_files = []

        # Store parsed dependencies grouped by directory.
        parsed_groups = {}

        # Step 2: Process every discovered file.
        for file_info in discovered_files:

            relative_path = file_info["path"]
            file_format = file_info["format"]

            full_path = root / relative_path

            # Identify the directory containing this file.
            directory = str(Path(relative_path).parent)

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

            # Store the result under its directory and format.
            if directory not in parsed_groups:
                parsed_groups[directory] = {}

            parsed_groups[directory].setdefault(
            file_format, []
            ).extend(result["dependencies"])

            # Step 5: Attach source file information to errors.
            for error in result["errors"]:
                errors.append({
                    "file": relative_path,
                    **error,
                })

            parsed_files.append(relative_path)

        # Step 6: Build the final dependency list.
        dependencies = []

        for directory, formats in parsed_groups.items():

            manifest_dependencies = formats.get(
                "package-json", []
            )

            lockfile_dependencies = formats.get(
                "npm-lock", []
            )

            # If both npm files exist, reconcile them.
            if "package-json" in formats and "npm-lock" in formats:

                reconciled = self.reconciler.reconcile(
                    manifest_dependencies,
                    lockfile_dependencies,
                )

                dependencies.extend(reconciled)

            else:
                # Preserve dependencies when only one file exists.
                dependencies.extend(manifest_dependencies)
                dependencies.extend(lockfile_dependencies)

            # Collect dependencies from other supported formats.
            for file_format, parsed_dependencies in formats.items():

                if file_format not in ("package-json", "npm-lock"):
                    dependencies.extend(parsed_dependencies)

        return {
            "dependencies": dependencies,
            "errors": errors,
            "parsed_files": parsed_files,
        }
