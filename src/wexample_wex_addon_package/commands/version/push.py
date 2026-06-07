from __future__ import annotations

from typing import TYPE_CHECKING

from wexample_cli.const.tags import AudienceTag, EffectTag, ScopeTag
from wexample_cli.decorator.command import command
from wexample_cli.decorator.middleware import middleware
from wexample_wex_addon_app.middleware.suite_or_each_package_middleware import (
    SuiteOrEachPackageMiddleware,
)
from wexample_wex_addon_app.workdir.code_base_workdir import CodeBaseWorkdir
from wexample_wex_core.const.globals import COMMAND_TYPE_ADDON

from wexample_wex_addon_package.const.tags import DomainTag

if TYPE_CHECKING:
    from wexample_cli.context.execution_context import ExecutionContext


@middleware(middleware=SuiteOrEachPackageMiddleware)
@command(
    type=COMMAND_TYPE_ADDON,
    description="Commit and push changes for a package. Use --all-packages to apply to all packages in suite.",
    tags=[
        DomainTag.PACKAGE,
        DomainTag.RELEASE,
        EffectTag.WRITE,
        AudienceTag.AGENT_SAFE,
        ScopeTag.LOCAL,
        ScopeTag.PACKAGE,
        ScopeTag.REMOTE,
    ],
)
def package__version__push(
    context: ExecutionContext,
    app_workdir: CodeBaseWorkdir,
) -> SuccessResponse:
    from wexample_app.response.success_response import SuccessResponse
    from wexample_helpers_git.const.common import GIT_BRANCH_MAIN

    package_name = app_workdir.get_package_name()
    app_workdir.commit_changes()
    app_workdir.push_to_deployment_remote(branch_name=GIT_BRANCH_MAIN)
    return SuccessResponse(kernel=context.kernel, message=f"Pushed {package_name}.")
