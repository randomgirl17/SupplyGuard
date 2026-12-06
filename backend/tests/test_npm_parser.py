
import json

from app.parsers.npm_parser import NpmParser


def test_npm_parser_extracts_dependencies(tmp_path):

    package_data = {
        "name": "supplyguard-test",
        "dependencies": {
            "express": "^4.18.2",
            "axios": "^1.6.0"
        },
        "devDependencies": {
            "jest": "^29.0.0"
        }
    }

    package_file = tmp_path / "package.json"

    package_file.write_text(
        json.dumps(package_data),
        encoding="utf-8"
    )

    parser = NpmParser()
    result = parser.parse(str(package_file))

    dependencies = result["dependencies"]

    assert len(dependencies) == 3

    assert dependencies[0].name == "express"
    assert dependencies[0].ecosystem == "npm"
    assert dependencies[0].version_specifier == "^4.18.2"

    assert dependencies[1].name == "axios"
    assert dependencies[2].name == "jest"


def test_npm_parser_handles_missing_file():

    parser = NpmParser()

    try:
        parser.parse("nonexistent_package.json")
        assert False, "Expected FileNotFoundError"
    except FileNotFoundError:
        pass
