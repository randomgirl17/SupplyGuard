
import json

from app.parsers.pipfile_lock_parser import PipfileLockParser


def test_parses_default_and_develop_dependencies(tmp_path):
    lockfile = tmp_path / "Pipfile.lock"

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

    result = PipfileLockParser().parse(str(lockfile))

    assert len(result["dependencies"]) == 2

    requests = next(d for d in result["dependencies"] if d.name == "requests")
    pytest = next(d for d in result["dependencies"] if d.name == "pytest")

    assert requests.resolved_version == "2.32.3"
    assert pytest.resolved_version == "8.3.2"
    assert requests.ecosystem == "PyPI"


def test_empty_lockfile(tmp_path):
    lockfile = tmp_path / "Pipfile.lock"
    lockfile.write_text("{}", encoding="utf-8")

    result = PipfileLockParser().parse(str(lockfile))

    assert result["dependencies"] == []
    assert result["errors"] == []


def test_malformed_json(tmp_path):
    lockfile = tmp_path / "Pipfile.lock"
    lockfile.write_text("{invalid json", encoding="utf-8")

    result = PipfileLockParser().parse(str(lockfile))

    assert result["dependencies"] == []
    assert len(result["errors"]) == 1


def test_missing_version(tmp_path):
    lockfile = tmp_path / "Pipfile.lock"

    data = {
        "default": {
            "requests": {}
        }
    }

    lockfile.write_text(json.dumps(data), encoding="utf-8")

    result = PipfileLockParser().parse(str(lockfile))

    assert result["dependencies"] == []
    assert len(result["errors"]) == 1


def test_invalid_package_entry(tmp_path):
    lockfile = tmp_path / "Pipfile.lock"

    data = {
        "default": {
            "requests": "invalid"
        }
    }

    lockfile.write_text(json.dumps(data), encoding="utf-8")

    result = PipfileLockParser().parse(str(lockfile))

    assert result["dependencies"] == []
    assert len(result["errors"]) == 1
