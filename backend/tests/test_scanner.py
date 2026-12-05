
from app.parsers.registry import ParserRegistry
from app.parsers.requirements_parsers import PythonRequirementsParser
from app.scanner.scanner import DependencyScanner


def test_scanner_parses_python_requirements(tmp_path):

    project = tmp_path / "project"
    project.mkdir()

    requirements = project / "requirements.txt"

    requirements.write_text(
        "requests==2.31.0\nflask>=3.0.0\n",
        encoding="utf-8",
    )

    registry = ParserRegistry()

    registry.register(
        "requirements",
        PythonRequirementsParser()
    )

    scanner = DependencyScanner(registry)

    result = scanner.scan(str(project))

    assert len(result["dependencies"]) == 2
    assert result["dependencies"][0].name == "requests"
    assert result["dependencies"][1].name == "flask"

    assert len(result["errors"]) == 0
    assert "requirements.txt" in result["parsed_files"]


def test_scanner_handles_unsupported_format(tmp_path):

    project = tmp_path / "project"
    project.mkdir()

    (project / "package.json").write_text(
        '{"dependencies": {"react": "^18.0.0"}}',
        encoding="utf-8",
    )

    registry = ParserRegistry()

    scanner = DependencyScanner(registry)

    result = scanner.scan(str(project))

    assert len(result["dependencies"]) == 0
    assert len(result["errors"]) == 1

    assert result["errors"][0]["file"] == "package.json"


def test_scanner_handles_empty_project(tmp_path):

    project = tmp_path / "empty_project"
    project.mkdir()

    registry = ParserRegistry()

    scanner = DependencyScanner(registry)

    result = scanner.scan(str(project))

    assert result["dependencies"] == []
    assert result["errors"] == []
    assert result["parsed_files"] == []
