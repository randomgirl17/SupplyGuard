
from pathlib import Path
from packaging.requirements import Requirement, InvalidRequirement

from app.models.dependency import Dependency
from app.parsers.base import DependencyParser, ParserResult


class PythonRequirementsParser:
    """
    Parser for Python requirements.txt files.
    """

    def parse(self, file_path: str) -> ParserResult:

        dependencies = []
        errors = []

        path = Path(file_path)

        if not path.exists():
            raise FileNotFoundError(
                f"Requirements file not found: {file_path}"
            )

        with path.open("r", encoding="utf-8") as file:
            for line_number, line in enumerate(file, start=1):

                line = line.strip()

                if not line or line.startswith("#"):
                    continue

                try:
                    requirement = Requirement(line)

                    dependency = Dependency(
                        name=requirement.name,
                        ecosystem="PyPI",
                        version_specifier=str(requirement.specifier),
                        extras=list(requirement.extras),
                        marker=str(requirement.marker)
                        if requirement.marker else None,
                        url=requirement.url,
                        source_file=path.name,
                    )

                    dependencies.append(dependency)

                except InvalidRequirement:
                    errors.append({
                        "line": line_number,
                        "content": line,
                        "reason": "Unsupported or invalid requirement syntax",
                    })

        return {
            "dependencies": dependencies,
            "errors": errors,
        }
