
from app.parsers.registry import ParserRegistry

from app.parsers.requirements_parsers import PythonRequirementsParser
from app.parsers.poetry_lock_parser import PoetryLockParser
from app.parsers.pipfile_lock_parser import PipfileLockParser
from app.parsers.npm_parser import NpmParser
from app.parsers.npm_lock_parser import NpmLockParser


def create_default_registry() -> ParserRegistry:
    """
    Create and populate the registry with all implemented parsers.
    """

    registry = ParserRegistry()

    # Python parsers
    registry.register("requirements", PythonRequirementsParser())
    registry.register("poetry", PoetryLockParser())
    registry.register("pipenv", PipfileLockParser())

    # JavaScript parsers
    registry.register("package-json", NpmParser())
    registry.register("npm-lock", NpmLockParser())

    return registry
