
import json

import pytest

from app.parsers.npm_lock_parser import NpmLockParser


def test_npm_lock_parser_extracts_dependencies(tmp_path):
    lockfile = tmp_path / "package-lock.json"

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
            "node_modules/body-parser": {
                "version": "1.20.2"
            },
            "node_modules/@types/node": {
                "version": "20.10.0"
            },
            "node_modules/express/node_modules/accepts": {
                "version": "1.3.8"
            }
        }
    }

    lockfile.write_text(json.dumps(data), encoding="utf-8")

    parser = NpmLockParser()
    result = parser.parse(str(lockfile))

    dependencies = result["dependencies"]

    assert len(dependencies) == 4

    assert dependencies[0].name == "express"
    assert dependencies[0].resolved_version == "4.18.2"

    assert dependencies[1].name == "body-parser"
    assert dependencies[1].resolved_version == "1.20.2"

    assert dependencies[2].name == "@types/node"
    assert dependencies[2].resolved_version == "20.10.0"

    assert dependencies[3].name == "accepts"
    assert dependencies[3].resolved_version == "1.3.8"

    assert all(dep.ecosystem == "npm" for dep in dependencies)
    assert result["errors"] == []


def test_npm_lock_parser_handles_missing_version(tmp_path):
    lockfile = tmp_path / "package-lock.json"

    data = {
        "lockfileVersion": 3,
        "packages": {
            "node_modules/express": {}
        }
    }

    lockfile.write_text(json.dumps(data), encoding="utf-8")

    parser = NpmLockParser()
    result = parser.parse(str(lockfile))

    assert result["dependencies"] == []
    assert len(result["errors"]) == 1
    assert result["errors"][0]["content"] == "node_modules/express"


def test_npm_lock_parser_rejects_unsupported_version(tmp_path):
    lockfile = tmp_path / "package-lock.json"

    data = {
        "lockfileVersion": 1,
        "dependencies": {}
    }

    lockfile.write_text(json.dumps(data), encoding="utf-8")

    parser = NpmLockParser()

    with pytest.raises(ValueError):
        parser.parse(str(lockfile))
