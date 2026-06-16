from __future__ import annotations

from typing import TYPE_CHECKING

from wexample_app.response.dict_response import DictResponse
from wexample_cli.const.tags import AudienceTag, EffectTag, ScopeTag
from wexample_cli.decorator.command import command
from wexample_cli.decorator.middleware import middleware
from wexample_wex_addon_app.middleware.package_suite_middleware import (
    PackageSuiteMiddleware,
)
from wexample_wex_addon_app.workdir.framework_packages_suite_workdir import (
    FrameworkPackageSuiteWorkdir,
)
from wexample_wex_core.const.globals import COMMAND_TYPE_ADDON

from wexample_wex_addon_package.const.tags import DomainTag

if TYPE_CHECKING:
    from wexample_cli.context.execution_context import ExecutionContext


@middleware(middleware=PackageSuiteMiddleware)
@command(
    type=COMMAND_TYPE_ADDON,
    description="List all packages in the suite with their paths and versions.",
    tags=[
        DomainTag.PACKAGE,
        EffectTag.READ_ONLY,
        AudienceTag.AGENT_SAFE,
        ScopeTag.LOCAL,
        ScopeTag.PACKAGE,
        ScopeTag.SUITE,
    ],
)
def package__suite__packages(
    context: ExecutionContext,
    app_workdir: FrameworkPackageSuiteWorkdir,
) -> None:
    return DictResponse(
        kernel=context.kernel,
        content={
            package.get_project_name(): {
                "path": str(package.get_path()),
                "version": package.get_setup_version(),
            }
            for package in app_workdir.get_ordered_packages()
        },
    )
