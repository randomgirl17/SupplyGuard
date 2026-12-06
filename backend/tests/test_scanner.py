
from app.parsers.registry import ParserRegistry
from app.parsers.requirements_parsers import PythonRequirementsParser
from app.scanner.scanner import DependencyScanner
from app.parsers.npm_parser import NpmParser
from app.parsers.npm_lock_parser import NpmLockParser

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
def test_scanner_parses_npm_package_json(tmp_path):

    project = tmp_path / "npm_project"
    project.mkdir()

    package_file = project / "package.json"

    package_file.write_text(
        """
        {
            "name": "supplyguard-test",
            "dependencies": {
                "express": "^4.18.2",
                "axios": "^1.6.0"
            },
            "devDependencies": {
                "jest": "^29.0.0"
            }
        }
        """,
        encoding="utf-8",
    )

    registry = ParserRegistry()

    registry.register(
        "package-json",
        NpmParser()
    )

    scanner = DependencyScanner(registry)

    result = scanner.scan(str(project))

    assert len(result["dependencies"]) == 3

    assert result["dependencies"][0].name == "express"
    assert result["dependencies"][1].name == "axios"
    assert result["dependencies"][2].name == "jest"

    assert all(
        dependency.ecosystem == "npm"
        for dependency in result["dependencies"]
    )

    assert len(result["errors"]) == 0
    assert "package.json" in result["parsed_files"]

def test_scanner_parses_npm_lockfile(tmp_path):
    import json

    project = tmp_path / "npm_project"
    project.mkdir()

    lockfile = project / "package-lock.json"

    data = {
        "name": "test-project",
        "lockfileVersion": 3,
        "packages": {
            "": {
                "name": "test-project"
            },
            "node_modules/express": {
                "version": "4.18.2"
            },
            "node_modules/axios": {
                "version": "1.6.0"
            }
        }
    }

    lockfile.write_text(
        json.dumps(data),
        encoding="utf-8"
    )

    registry = ParserRegistry()
    registry.register("npm-lock", NpmLockParser())

    scanner = DependencyScanner(registry)
    result = scanner.scan(str(project))

    assert len(result["dependencies"]) == 2

    assert result["dependencies"][0].name == "express"
    assert result["dependencies"][0].resolved_version == "4.18.2"

    assert result["dependencies"][1].name == "axios"
    assert result["dependencies"][1].resolved_version == "1.6.0"

    assert result["errors"] == []
    assert "package-lock.json" in result["parsed_files"]

