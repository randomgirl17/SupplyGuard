
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Dependency:
    """
    Universal representation of a software dependency.
    """

    name: str
    ecosystem: str

    # Version constraint declared in the manifest.
    version_specifier: str = ""

    # Exact version obtained from a lockfile.
    resolved_version: Optional[str] = None

    # Additional dependency metadata.
    extras: list[str] = field(default_factory=list)
    marker: Optional[str] = None
    url: Optional[str] = None

    # File from which the dependency was extracted.
    source_file: Optional[str] = None
    dependency_path: Optional[str] = None
