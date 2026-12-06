
from app.models.dependency import Dependency


class DependencyReconciler:

    def reconcile(
        self,
        manifest_dependencies: list[Dependency],
        lockfile_dependencies: list[Dependency],
    ) -> list[Dependency]:

        manifest_map = {
            dependency.name: dependency
            for dependency in manifest_dependencies
        }

        reconciled = []

        for locked_dependency in lockfile_dependencies:

            # Only root-level installations can be matched
            # to dependencies in the root package.json.
            expected_path = (
                f"node_modules/{locked_dependency.name}"
            )

            is_root_dependency = (
                locked_dependency.dependency_path == expected_path
            )

            manifest_dependency = None

            if is_root_dependency:
                manifest_dependency = manifest_map.get(
                    locked_dependency.name
                )

            if manifest_dependency:
                reconciled_dependency = Dependency(
                    name=locked_dependency.name,
                    ecosystem=locked_dependency.ecosystem,
                    version_specifier=(
                        manifest_dependency.version_specifier
                    ),
                    resolved_version=(
                        locked_dependency.resolved_version
                    ),
                    extras=manifest_dependency.extras,
                    marker=manifest_dependency.marker,
                    url=manifest_dependency.url,
                    source_file=manifest_dependency.source_file,
                    dependency_path=locked_dependency.dependency_path,
                )
            else:
                reconciled_dependency = locked_dependency

            reconciled.append(reconciled_dependency)

        return reconciled
