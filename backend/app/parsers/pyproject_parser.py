
import tomllib
from pathlib import Path

from packaging.requirements import Requirement, InvalidRequirement

from app.models.dependency import Dependency
from app.parsers.base import ParserResult


class PyProjectParser:
    def parse(self, file_path: str) -> ParserResult:
        dependencies = []
        errors = []
        path = Path(file_path)

        try:
            with path.open("rb") as file:
                data = tomllib.load(file)

        except (OSError, tomllib.TOMLDecodeError) as error:
            return {
                "dependencies": [],
                "errors": [{
                    "line": 0,
                    "content": path.name,
                    "reason": str(error)
                }]
            }

        # PEP 621 dependencies
        project = data.get("project", {})

        if isinstance(project, dict):
            dependencies.extend(
                self._parse_dependency_list(
                    project.get("dependencies", []),
                    path.name,
                    errors
                )
            )

            # Optional dependencies
            optional = project.get("optional-dependencies", {})

            if isinstance(optional, dict):
                for group in optional.values():
                    dependencies.extend(
                        self._parse_dependency_list(
                            group,
                            path.name,
                            errors
                        )
                    )

        # Poetry dependencies
        tool = data.get("tool", {})

        if isinstance(tool, dict):
            poetry = tool.get("poetry", {})

            if isinstance(poetry, dict):
                poetry_dependencies = poetry.get("dependencies", {})

                if isinstance(poetry_dependencies, dict):
                    for name, version in poetry_dependencies.items():

                        # Poetry uses Python as a special dependency
                        if name.lower() == "python":
                            continue

                        if isinstance(version, str):
                            requirement_string = f"{name}{version}"

                        elif isinstance(version, dict):
                            version_specifier = version.get("version", "")
                            requirement_string = f"{name}{version_specifier}"

                        else:
                            errors.append({
                                "line": 0,
                                "content": str(name),
                                "reason": "Invalid Poetry dependency"
                            })
                            continue

                        try:
                            requirement = Requirement(requirement_string)

                            dependencies.append(
                                Dependency(
                                    name=requirement.name,
                                    ecosystem="PyPI",
                                    version_specifier=str(requirement.specifier),
                                    extras=list(requirement.extras),
                                    marker=str(requirement.marker) if requirement.marker else None,
                                    url=requirement.url,
                                    source_file=path.name
                                )
                            )

                        except InvalidRequirement as error:
                            errors.append({
                                "line": 0,
                                "content": requirement_string,
                                "reason": str(error)
                            })

        return {
            "dependencies": dependencies,
            "errors": errors
        }

    def _parse_dependency_list(
        self,
        dependency_list,
        source_file,
        errors
    ):
        dependencies = []

        if not isinstance(dependency_list, list):
            errors.append({
                "line": 0,
                "content": str(dependency_list),
                "reason": "Dependencies must be a list"
            })
            return dependencies

        for item in dependency_list:
            try:
                requirement = Requirement(item)

                dependencies.append(
                    Dependency(
                        name=requirement.name,
                        ecosystem="PyPI",
                        version_specifier=str(requirement.specifier),
                        extras=list(requirement.extras),
                        marker=str(requirement.marker) if requirement.marker else None,
                        url=requirement.url,
                        source_file=source_file
                    )
                )

            except (InvalidRequirement, TypeError) as error:
                errors.append({
                    "line": 0,
                    "content": str(item),
                    "reason": str(error)
                })

        return dependencies
