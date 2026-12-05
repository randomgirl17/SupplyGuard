
from app.parsers.requirements_parsers import PythonRequirementsParser


def test_parse_basic_requirements(tmp_path):
    requirements = tmp_path / "requirements.txt"

    requirements.write_text(
        """
requests==2.31.0
flask>=3.0.0
numpy
# This is a comment
django~=5.0
""",
        encoding="utf-8",
    )

    parser = PythonRequirementsParser()
    result = parser.parse(str(requirements))

    dependencies = result["dependencies"]

    assert len(dependencies) == 4

    assert dependencies[0].name == "requests"
    assert dependencies[0].version_specifier == "==2.31.0"

    assert dependencies[1].name == "flask"
    assert dependencies[1].version_specifier == ">=3.0.0"

    assert dependencies[2].name == "numpy"
    assert dependencies[2].version_specifier == ""

    assert dependencies[3].name == "django"


def test_parse_invalid_requirement(tmp_path):
    requirements = tmp_path / "requirements.txt"

    requirements.write_text(
        "requests==2.31.0\ninvalid requirement !!!\n",
        encoding="utf-8",
    )

    parser = PythonRequirementsParser()
    result = parser.parse(str(requirements))

    assert len(result["dependencies"]) == 1
    assert len(result["errors"]) == 1
    assert result["errors"][0]["line"] == 2


def test_parse_environment_marker(tmp_path):
    requirements = tmp_path / "requirements.txt"

    requirements.write_text(
        'importlib-metadata; python_version < "3.10"\n',
        encoding="utf-8",
    )

    parser = PythonRequirementsParser()
    result = parser.parse(str(requirements))

    dependency = result["dependencies"][0]

    assert dependency.name == "importlib-metadata"
    assert dependency.marker == 'python_version < "3.10"'
