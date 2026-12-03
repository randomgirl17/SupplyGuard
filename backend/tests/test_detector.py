
from pathlib import Path
from app.parsers.detector import discover_dependency_files
from app.parsers.detector import identify_file


def test_identify_python_file():
    result = identify_file(Path("requirements.txt"))

    assert result == {
        "ecosystem": "PyPI",
        "format": "requirements",
    }


def test_identify_javascript_file():
    result = identify_file(Path("package-lock.json"))

    assert result == {
        "ecosystem": "npm",
        "format": "npm-lock",
    }


def test_ignore_unrelated_file():
    result = identify_file(Path("main.py"))

    assert result is None

def test_recursive_discovery(tmp_path):
    project = tmp_path / "project"

    frontend = project / "frontend"
    backend = project / "backend"

    frontend.mkdir(parents=True)
    backend.mkdir(parents=True)

    (project / "requirements.txt").write_text(
        "requests==2.31.0"
    )

    (frontend / "package.json").write_text(
        '{"dependencies": {"react": "^18.0.0"}}'
    )

    (backend / "requirements-dev.txt").write_text(
        "pytest==8.0.0"
    )

    (project / "README.md").write_text("My project")

    results = discover_dependency_files(str(project))

    assert len(results) == 3
