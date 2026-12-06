
from app.models.dependency import Dependency
from app.scanner.reconciler import DependencyReconciler


def test_reconciler_matches_manifest_and_lockfile():
    manifest_dependencies = [
        Dependency(
            name="express",
            ecosystem="npm",
            version_specifier="^4.18.0",
            source_file="package.json",
        ),
        Dependency(
            name="axios",
            ecosystem="npm",
            version_specifier="^1.6.0",
            source_file="package.json",
        ),
    ]

    lockfile_dependencies = [
        Dependency(
            name="express",
            ecosystem="npm",
            resolved_version="4.18.2",
            source_file="package-lock.json",
            dependency_path="node_modules/express",
        ),
        Dependency(
            name="axios",
            ecosystem="npm",
            resolved_version="1.6.0",
            source_file="package-lock.json",
            dependency_path="node_modules/axios",
        ),
    ]

    reconciler = DependencyReconciler()

    result = reconciler.reconcile(
        manifest_dependencies,
        lockfile_dependencies,
    )

    assert len(result) == 2

    assert result[0].name == "express"
    assert result[0].version_specifier == "^4.18.0"
    assert result[0].resolved_version == "4.18.2"

    assert result[1].name == "axios"
    assert result[1].version_specifier == "^1.6.0"
    assert result[1].resolved_version == "1.6.0"


def test_reconciler_preserves_transitive_dependencies():
    manifest_dependencies = [
        Dependency(
            name="express",
            ecosystem="npm",
            version_specifier="^4.18.0",
        )
    ]

    lockfile_dependencies = [
        Dependency(
            name="express",
            ecosystem="npm",
            resolved_version="4.18.2",
            dependency_path="node_modules/express",
        ),
        Dependency(
            name="body-parser",
            ecosystem="npm",
            resolved_version="1.20.2",
            dependency_path="node_modules/body-parser",
        ),
    ]

    reconciler = DependencyReconciler()

    result = reconciler.reconcile(
        manifest_dependencies,
        lockfile_dependencies,
    )

    assert len(result) == 2

    assert result[0].name == "express"
    assert result[0].version_specifier == "^4.18.0"

    assert result[1].name == "body-parser"
    assert result[1].resolved_version == "1.20.2"


def test_reconciler_preserves_multiple_installed_versions():
    manifest_dependencies = [
        Dependency(
            name="lodash",
            ecosystem="npm",
            version_specifier="^4.17.0",
        )
    ]

    lockfile_dependencies = [
        Dependency(
            name="lodash",
            ecosystem="npm",
            resolved_version="4.17.21",
            dependency_path="node_modules/lodash",
        ),
        Dependency(
            name="lodash",
            ecosystem="npm",
            resolved_version="3.10.1",
            dependency_path="node_modules/express/node_modules/lodash",
        ),
    ]

    reconciler = DependencyReconciler()

    result = reconciler.reconcile(
        manifest_dependencies,
        lockfile_dependencies,
    )

    assert len(result) == 2

    assert result[0].resolved_version == "4.17.21"
    assert result[1].resolved_version == "3.10.1"

    assert result[0].dependency_path != result[1].dependency_path
    assert result[0].version_specifier == "^4.17.0"
    assert result[1].version_specifier == ""
