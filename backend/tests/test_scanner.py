import json
from app.parsers.registry import ParserRegistry
from app.parsers.requirements_parsers import PythonRequirementsParser
from app.scanner.scanner import DependencyScanner
from app.parsers.npm_parser import NpmParser
from app.parsers.npm_lock_parser import NpmLockParser
from app.parsers.default_registry import create_default_registry
from app.parsers.default_registry import create_default_registry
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

def test_scanner_reconciles_npm_manifest_and_lockfile(tmp_path):
    project = tmp_path / "complete_project"
    project.mkdir()

    package_json = {
        "dependencies": {
            "express": "^4.18.0",
            "axios": "^1.6.0"
        }
    }

    package_lock = {
        "name": "complete-project",
        "lockfileVersion": 3,
        "packages": {
            "": {
                "name": "complete-project"
            },
            "node_modules/express": {
                "version": "4.18.2"
            },
            "node_modules/axios": {
                "version": "1.6.0"
            },
            "node_modules/body-parser": {
                "version": "1.20.2"
            }
        }
    }

    (project / "package.json").write_text(
        json.dumps(package_json),
        encoding="utf-8"
    )

    (project / "package-lock.json").write_text(
        json.dumps(package_lock),
        encoding="utf-8"
    )

    registry = ParserRegistry()
    registry.register("package-json", NpmParser())
    registry.register("npm-lock", NpmLockParser())

    scanner = DependencyScanner(registry)
    result = scanner.scan(str(project))

    dependencies = result["dependencies"]

    assert len(dependencies) == 3

    express = next(d for d in dependencies if d.name == "express")
    axios = next(d for d in dependencies if d.name == "axios")
    body_parser = next(
        d for d in dependencies if d.name == "body-parser"
    )

    assert express.version_specifier == "^4.18.0"
    assert express.resolved_version == "4.18.2"

    assert axios.version_specifier == "^1.6.0"
    assert axios.resolved_version == "1.6.0"

    assert body_parser.resolved_version == "1.20.2"

    assert result["errors"] == []
    assert len(result["parsed_files"]) == 2

def test_scanner_parses_poetry_lockfile(tmp_path):

    # Create a temporary project directory.
    project = tmp_path / "poetry_project"
    project.mkdir()

    # Create a sample Poetry lockfile.
    lockfile = project / "poetry.lock"

    lockfile.write_text(
        """
[[package]]
name = "requests"
version = "2.32.3"

[[package]]
name = "certifi"
version = "2024.8.30"
""",
        encoding="utf-8",
    )

    # Initialize all implemented parsers.
    registry = create_default_registry()

    # Create the scanner.
    scanner = DependencyScanner(registry)

    # Scan the project.
    result = scanner.scan(str(project))

    dependencies = result["dependencies"]

    # Verify extracted dependencies.
    assert len(dependencies) == 2

    requests = next(
        d for d in dependencies if d.name == "requests"
    )

    certifi = next(
        d for d in dependencies if d.name == "certifi"
    )

    assert requests.ecosystem == "PyPI"
    assert requests.resolved_version == "2.32.3"

    assert certifi.ecosystem == "PyPI"
    assert certifi.resolved_version == "2024.8.30"

    # Verify scanner results.
    assert result["errors"] == []
    assert "poetry.lock" in result["parsed_files"]

def test_scanner_parses_pipfile_lock(tmp_path):
    import json

    project = tmp_path / "pipenv_project"
    project.mkdir()

    lockfile = project / "Pipfile.lock"

    data = {
        "_meta": {},
        "default": {
            "requests": {"version": "==2.32.3"}
        },
        "develop": {
            "pytest": {"version": "==8.3.2"}
        }
    }

    lockfile.write_text(json.dumps(data), encoding="utf-8")

    registry = create_default_registry()
    scanner = DependencyScanner(registry)

    result = scanner.scan(str(project))
    dependencies = result["dependencies"]

    assert len(dependencies) == 2

    requests = next(d for d in dependencies if d.name == "requests")
    pytest = next(d for d in dependencies if d.name == "pytest")

    assert requests.resolved_version == "2.32.3"
    assert pytest.resolved_version == "8.3.2"

    assert result["errors"] == []
    assert "Pipfile.lock" in result["parsed_files"]

def test_scanner_parses_pnpm_lockfile(tmp_path):
    project = tmp_path / "pnpm_project"
    project.mkdir()

    lockfile = project / "pnpm-lock.yaml"

    lockfile.write_text(
        """
lockfileVersion: '9.0'

packages:
  express@4.18.2:
    resolution:
      integrity: sha512-example

  'axios@1.6.0':
    resolution:
      integrity: sha512-example
""",
        encoding="utf-8",
    )

    registry = create_default_registry()
    scanner = DependencyScanner(registry)

    result = scanner.scan(str(project))

    dependencies = result["dependencies"]

    assert len(dependencies) == 2

    express = next(d for d in dependencies if d.name == "express")
    axios = next(d for d in dependencies if d.name == "axios")

    assert express.resolved_version == "4.18.2"
    assert axios.resolved_version == "1.6.0"

    assert result["errors"] == []
    assert "pnpm-lock.yaml" in result["parsed_files"]

def test_scanner_parses_yarn_lockfile(tmp_path):
    project = tmp_path / "yarn_project"
    project.mkdir()

    lockfile = project / "yarn.lock"

    lockfile.write_text(
        """
# yarn lockfile v1

express@^4.18.0:
  version "4.18.2"

axios@^1.6.0:
  version "1.6.0"
""",
        encoding="utf-8",
    )

    registry = create_default_registry()
    scanner = DependencyScanner(registry)

    result = scanner.scan(str(project))

    dependencies = result["dependencies"]

    assert len(dependencies) == 2

    express = next(d for d in dependencies if d.name == "express")
    axios = next(d for d in dependencies if d.name == "axios")

    assert express.resolved_version == "4.18.2"
    assert axios.resolved_version == "1.6.0"

    assert result["errors"] == []
    assert "yarn.lock" in result["parsed_files"]





