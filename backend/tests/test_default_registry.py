
from app.parsers.default_registry import create_default_registry


def test_default_registry_contains_all_implemented_parsers():

    registry = create_default_registry()

    assert set(registry.supported_formats()) == {
        "requirements",
        "poetry",
        "package-json",
        "npm-lock",
    }


def test_default_registry_returns_poetry_parser():

    registry = create_default_registry()

    parser = registry.get_parser("poetry")

    assert parser.__class__.__name__ == "PoetryLockParser"
