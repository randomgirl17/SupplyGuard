
import pytest

from app.parsers.registry import ParserRegistry
from app.parsers.requirements_parsers import PythonRequirementsParser


def test_register_and_get_parser():

    registry = ParserRegistry()
    parser = PythonRequirementsParser()

    registry.register("requirements", parser)

    retrieved_parser = registry.get_parser("requirements")

    assert retrieved_parser is parser


def test_register_duplicate_parser():

    registry = ParserRegistry()

    registry.register(
        "requirements",
        PythonRequirementsParser()
    )

    with pytest.raises(ValueError):
        registry.register(
            "requirements",
            PythonRequirementsParser()
        )


def test_get_unregistered_parser():

    registry = ParserRegistry()

    with pytest.raises(ValueError):
        registry.get_parser("npm-lock")


def test_supported_formats():

    registry = ParserRegistry()

    registry.register(
        "requirements",
        PythonRequirementsParser()
    )

    assert registry.supported_formats() == ["requirements"]
