
import pytest

from app.parsers.yarn_lock_parser import YarnLockParser


@pytest.fixture
def parser():
    return YarnLockParser()


def create_lockfile(tmp_path, content):
    file_path = tmp_path / "yarn.lock"
    file_path.write_text(content, encoding="utf-8")
    return str(file_path)


def test_parse_regular_package(parser, tmp_path):
    content = '''
# yarn lockfile v1

lodash@^4.17.20:
  version "4.17.21"
  resolved "https://registry.yarnpkg.com/lodash/-/lodash-4.17.21.tgz"
'''

    result = parser.parse(create_lockfile(tmp_path, content))

    assert len(result["dependencies"]) == 1
    assert result["dependencies"][0].name == "lodash"
    assert result["dependencies"][0].resolved_version == "4.17.21"
    assert result["errors"] == []


def test_parse_scoped_package(parser, tmp_path):
    content = '''
"@babel/core@^7.0.0":
  version "7.12.13"
'''

    result = parser.parse(create_lockfile(tmp_path, content))

    dependency = result["dependencies"][0]

    assert dependency.name == "@babel/core"
    assert dependency.resolved_version == "7.12.13"


def test_parse_multiple_selectors(parser, tmp_path):
    content = '''
lodash@^4.17.20, lodash@^4.17.21:
  version "4.17.21"
'''

    result = parser.parse(create_lockfile(tmp_path, content))

    assert len(result["dependencies"]) == 1
    assert result["dependencies"][0].name == "lodash"
    assert result["dependencies"][0].resolved_version == "4.17.21"


def test_parse_multiple_packages(parser, tmp_path):
    content = '''
lodash@^4.17.20:
  version "4.17.21"

react@^18.0.0:
  version "18.2.0"
'''

    result = parser.parse(create_lockfile(tmp_path, content))

    assert len(result["dependencies"]) == 2
    assert result["errors"] == []


def test_missing_version(parser, tmp_path):
    content = '''
lodash@^4.17.20:
  resolved "https://example.com/lodash.tgz"
'''

    result = parser.parse(create_lockfile(tmp_path, content))

    assert result["dependencies"] == []
    assert len(result["errors"]) == 1


def test_invalid_version(parser, tmp_path):
    content = '''
lodash@^4.17.20:
  version "invalid"
'''

    result = parser.parse(create_lockfile(tmp_path, content))

    assert result["dependencies"] == []
    assert len(result["errors"]) == 1


def test_reject_yarn_berry(parser, tmp_path):
    content = '''
__metadata:
  version: 6
  cacheKey: 8
'''

    file_path = create_lockfile(tmp_path, content)

    with pytest.raises(ValueError, match="Yarn Berry"):
        parser.parse(file_path)


def test_missing_file(parser, tmp_path):
    file_path = tmp_path / "missing-yarn.lock"

    with pytest.raises(FileNotFoundError):
        parser.parse(str(file_path))


def test_empty_lockfile(parser, tmp_path):
    result = parser.parse(create_lockfile(tmp_path, ""))

    assert result["dependencies"] == []
    assert result["errors"] == []
