
from app.parsers.pyproject_parser import PyProjectParser


def test_parse_standard_project_dependencies(tmp_path):
    pyproject = tmp_path / "pyproject.toml"

    pyproject.write_text("""
[project]
name = "demo"
dependencies = [
    "requests>=2.0",
    "numpy>=1.24"
]
""")

    parser = PyProjectParser()
    result = parser.parse(str(pyproject))

    assert len(result["dependencies"]) == 2
    assert result["dependencies"][0].name == "requests"
    assert result["dependencies"][0].version_specifier == ">=2.0"
    assert result["dependencies"][1].name == "numpy"
    assert result["errors"] == []


def test_parse_optional_dependencies(tmp_path):
    pyproject = tmp_path / "pyproject.toml"

    pyproject.write_text("""
[project.optional-dependencies]
dev = [
    "pytest>=7.0",
    "black>=23.0"
]
""")

    parser = PyProjectParser()
    result = parser.parse(str(pyproject))

    names = {dep.name for dep in result["dependencies"]}

    assert names == {"pytest", "black"}
    assert result["errors"] == []


def test_parse_poetry_dependencies(tmp_path):
    pyproject = tmp_path / "pyproject.toml"

    pyproject.write_text("""
[tool.poetry.dependencies]
python = ">=3.11"
requests = ">=2.0"
numpy = ">=1.24"
""")

    parser = PyProjectParser()
    result = parser.parse(str(pyproject))

    names = {dep.name for dep in result["dependencies"]}

    assert names == {"requests", "numpy"}
    assert "python" not in names
    assert result["errors"] == []


def test_invalid_dependency_generates_error(tmp_path):
    pyproject = tmp_path / "pyproject.toml"

    pyproject.write_text("""
[project]
dependencies = [
    "requests>=2.0",
    "this is not a valid requirement ???"
]
""")

    parser = PyProjectParser()
    result = parser.parse(str(pyproject))

    assert len(result["dependencies"]) == 1
    assert result["dependencies"][0].name == "requests"
    assert len(result["errors"]) == 1


def test_malformed_toml(tmp_path):
    pyproject = tmp_path / "pyproject.toml"

    pyproject.write_text("""
[project
dependencies = ["requests>=2.0"]
""")

    parser = PyProjectParser()
    result = parser.parse(str(pyproject))

    assert result["dependencies"] == []
    assert len(result["errors"]) == 1


def test_empty_dependencies(tmp_path):
    pyproject = tmp_path / "pyproject.toml"

    pyproject.write_text("""
[project]
name = "demo"
dependencies = []
""")

    parser = PyProjectParser()
    result = parser.parse(str(pyproject))

    assert result["dependencies"] == []
    assert result["errors"] == []
