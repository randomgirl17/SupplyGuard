
from pathlib import Path
import os
# Directories that we don't need to scan.
IGNORED_DIRECTORIES = {
    ".git",
    ".venv",
    "venv",
    "node_modules",
    "__pycache__",
    "build",
    "dist",
    "target",
}

# Maps dependency filenames to their ecosystems and formats.
SUPPORTED_FILES = {
    "requirements.txt": ("PyPI", "requirements"),
    "poetry.lock": ("PyPI", "poetry"),
    "Pipfile.lock": ("PyPI", "pipenv"),
    "pyproject.toml": ("PyPI", "pyproject"),

    "package.json": ("npm", "package-json"),
    "package-lock.json": ("npm", "npm-lock"),
    "yarn.lock": ("npm", "yarn"),
    "pnpm-lock.yaml": ("npm", "pnpm"),

    "pom.xml": ("Maven", "maven"),
    "gradle.lockfile": ("Maven", "gradle"),

    "Cargo.toml": ("crates.io", "cargo-manifest"),
    "Cargo.lock": ("crates.io", "cargo-lock"),

    "composer.json": ("Packagist", "composer-json"),
    "composer.lock": ("Packagist", "composer-lock"),
}


def identify_file(file_path: Path):
    """
    Identify whether a file is a supported dependency file.
    """

    filename = file_path.name

    # Handle requirements-dev.txt, requirements-test.txt, etc.
    if filename.startswith("requirements") and filename.endswith(".txt"):
        return {
            "ecosystem": "PyPI",
            "format": "requirements",
        }

    if filename in SUPPORTED_FILES:
        ecosystem, file_format = SUPPORTED_FILES[filename]

        return {
            "ecosystem": ecosystem,
            "format": file_format,
        }

    return None

def discover_dependency_files(project_path: str):
    """
    Recursively discover supported dependency files
    inside a project directory.
    """

    root = Path(project_path)

    if not root.exists():
        raise FileNotFoundError(
            f"Project directory does not exist: {project_path}"
        )

    if not root.is_dir():
        raise NotADirectoryError(
            f"Expected a directory: {project_path}"
        )

    discovered_files = []

    for current_dir, directories, filenames in os.walk(
        root,
        followlinks=False
    ):

        # Skip directories we don't want to scan.
        directories[:] = [
            directory
            for directory in directories
            if directory not in IGNORED_DIRECTORIES
        ]

        for filename in filenames:

            file_path = Path(current_dir) / filename

            # Ignore symbolic links.
            if file_path.is_symlink():
                continue

            metadata = identify_file(file_path)

            if metadata is None:
                continue

            discovered_files.append({
                "path": str(file_path.relative_to(root)),
                "ecosystem": metadata["ecosystem"],
                "format": metadata["format"],
            })

    return discovered_files

