
from app.parsers.default_registry import create_default_registry
from app.parsers.pyproject_parser import PyProjectParser
from app.parsers.yarn_lock_parser import YarnLockParser
def test_default_registry_contains_all_implemented_parsers():

    registry = create_default_registry()

    assert set(registry.supported_formats()) == {
        "requirements",
        "poetry",
        "pipenv",
        "pyproject",
        "pnpm",
        "yarn",
        "package-json",
        "npm-lock",
    }


def test_default_registry_returns_poetry_parser():

    registry = create_default_registry()

    parser = registry.get_parser("poetry")

    assert parser.__class__.__name__ == "PoetryLockParser"
def test_default_registry_returns_pipfile_lock_parser():
    registry = create_default_registry()
    parser = registry.get_parser("pipenv")

    assert parser.__class__.__name__ == "PipfileLockParser"
def test_default_registry_returns_pyproject_parser():

    registry = create_default_registry()


    parser = registry.get_parser("pyproject")

    assert isinstance(parser, PyProjectParser)
def test_default_registry_returns_yarn_parser():
    registry = create_default_registry()

    parser = registry.get_parser("yarn")

    assert isinstance(parser, YarnLockParser)