
import pytest

from app.parsers.pnpm_lock_parser import PnpmLockParser


@pytest.fixture
def parser():
    return PnpmLockParser()


def create_lockfile(tmp_path, content):
    file_path = tmp_path / "pnpm-lock.yaml"
    file_path.write_text(content, encoding="utf-8")
    return str(file_path)


def test_parse_regular_package(parser, tmp_path):
    content = """
lockfileVersion: '9.0'
packages:
  express@4.18.2:
    resolution:
      integrity: sha512-example
"""

    file_path = create_lockfile(tmp_path, content)
    result = parser.parse(file_path)

    assert len(result["dependencies"]) == 1

    dependency = result["dependencies"][0]

    assert dependency.name == "express"
    assert dependency.ecosystem == "npm"
    assert dependency.resolved_version == "4.18.2"
    assert dependency.source_file == "pnpm-lock.yaml"
    assert result["errors"] == []


def test_parse_scoped_package(parser, tmp_path):
    content = """
lockfileVersion: '9.0'
packages:
  '@types/node@20.11.5':
    resolution:
      integrity: sha512-example
"""

    file_path = create_lockfile(tmp_path, content)
    result = parser.parse(file_path)

    dependency = result["dependencies"][0]

    assert dependency.name == "@types/node"
    assert dependency.resolved_version == "20.11.5"


def test_parse_peer_dependency_suffix(parser, tmp_path):
    content = """
lockfileVersion: '9.0'
packages:
  'react-dom@18.2.0(react@18.2.0)':
    resolution:
      integrity: sha512-example
"""

    file_path = create_lockfile(tmp_path, content)
    result = parser.parse(file_path)

    dependency = result["dependencies"][0]

    assert dependency.name == "react-dom"
    assert dependency.resolved_version == "18.2.0"


def test_reject_invalid_version(parser, tmp_path):
    content = """
lockfileVersion: '9.0'
packages:
  express@hello:
    resolution:
      integrity: sha512-example
"""

    file_path = create_lockfile(tmp_path, content)
    result = parser.parse(file_path)

    assert result["dependencies"] == []
    assert len(result["errors"]) == 1


def test_reject_unsupported_lockfile_version(parser, tmp_path):
    content = """
lockfileVersion: '6.0'
packages: {}
"""

    file_path = create_lockfile(tmp_path, content)

    with pytest.raises(ValueError, match="Unsupported pnpm lockfile"):
        parser.parse(file_path)


def test_invalid_yaml(parser, tmp_path):
    content = """
lockfileVersion: [this is invalid
"""

    file_path = create_lockfile(tmp_path, content)

    with pytest.raises(ValueError, match="Invalid pnpm-lock.yaml"):
        parser.parse(file_path)


def test_missing_lockfile(parser, tmp_path):
    file_path = tmp_path / "missing-pnpm-lock.yaml"

    with pytest.raises(FileNotFoundError):
        parser.parse(str(file_path))


def test_invalid_package_entry(parser, tmp_path):
    content = """
lockfileVersion: '9.0'
packages:
  express@4.18.2: invalid-entry
"""

    file_path = create_lockfile(tmp_path, content)
    result = parser.parse(file_path)

    assert result["dependencies"] == []
    assert len(result["errors"]) == 1
    assert result["errors"][0]["reason"] == "Invalid package entry"


def test_empty_packages(parser, tmp_path):
    content = """
lockfileVersion: '9.0'
packages: {}
"""

    file_path = create_lockfile(tmp_path, content)
    result = parser.parse(file_path)

    assert result["dependencies"] == []
    assert result["errors"] == []
