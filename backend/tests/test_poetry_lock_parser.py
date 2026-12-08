
from app.parsers.poetry_lock_parser import PoetryLockParser


def test_parse_valid_poetry_lockfile(tmp_path):
    lockfile = tmp_path / "poetry.lock"

    lockfile.write_text(
        """
[[package]]
name = "requests"
version = "2.32.3"

[[package]]
name = "certifi"
version = "2024.8.30"
""",
        encoding="utf-8"
    )

    parser = PoetryLockParser()
    result = parser.parse(str(lockfile))

    assert len(result["dependencies"]) == 2
    assert result["dependencies"][0].name == "requests"
    assert result["dependencies"][0].resolved_version == "2.32.3"
    assert result["dependencies"][1].name == "certifi"
    assert result["dependencies"][1].resolved_version == "2024.8.30"
    assert result["errors"] == []


def test_parse_empty_lockfile(tmp_path):
    lockfile = tmp_path / "poetry.lock"
    lockfile.write_text("", encoding="utf-8")

    parser = PoetryLockParser()
    result = parser.parse(str(lockfile))

    assert result["dependencies"] == []
    assert result["errors"] == []


def test_parse_malformed_toml(tmp_path):
    lockfile = tmp_path / "poetry.lock"

    lockfile.write_text(
        '[[package]\nname = "requests"\n',
        encoding="utf-8"
    )

    parser = PoetryLockParser()
    result = parser.parse(str(lockfile))

    assert result["dependencies"] == []
    assert len(result["errors"]) == 1


def test_package_with_missing_name(tmp_path):
    lockfile = tmp_path / "poetry.lock"

    lockfile.write_text(
        """
[[package]]
version = "2.32.3"
""",
        encoding="utf-8"
    )

    parser = PoetryLockParser()
    result = parser.parse(str(lockfile))

    assert result["dependencies"] == []
    assert len(result["errors"]) == 1
    assert "name" in result["errors"][0]["reason"].lower()


def test_package_with_missing_version(tmp_path):
    lockfile = tmp_path / "poetry.lock"

    lockfile.write_text(
        """
[[package]]
name = "requests"
""",
        encoding="utf-8"
    )

    parser = PoetryLockParser()
    result = parser.parse(str(lockfile))

    assert result["dependencies"] == []
    assert len(result["errors"]) == 1
    assert "version" in result["errors"][0]["reason"].lower()
