
from app.parsers.registry import ParserRegistry
from app.parsers.pyproject_parser import PyProjectParser
from app.parsers.requirements_parsers import PythonRequirementsParser
from app.parsers.poetry_lock_parser import PoetryLockParser
from app.parsers.pipfile_lock_parser import PipfileLockParser
from app.parsers.npm_parser import NpmParser
from app.parsers.npm_lock_parser import NpmLockParser
from app.parsers.pnpm_lock_parser import PnpmLockParser
from app.parsers.yarn_lock_parser import YarnLockParser
def create_default_registry() -> ParserRegistry:
    """
    Create and populate the registry with all implemented parsers.
    """

    registry = ParserRegistry()

    # Python parsers
    registry.register("requirements", PythonRequirementsParser())
    registry.register("poetry", PoetryLockParser())
    registry.register("pipenv", PipfileLockParser())
    registry.register("pyproject", PyProjectParser())
    # JavaScript parsers
    registry.register("package-json", NpmParser())
    registry.register("npm-lock", NpmLockParser())
    registry.register("pnpm", PnpmLockParser())
    registry.register("yarn", YarnLockParser())

    return registry
