from __future__ import annotations

from typing import TYPE_CHECKING

from wexample_cli.const.tags import AudienceTag, EffectTag, ScopeTag
from wexample_cli.decorator.command import command
from wexample_cli.decorator.middleware import middleware
from wexample_cli.decorator.option import option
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


@option(
    name="command",
    type=str,
    required=True,
    description='The full shell command to execute, e.g. "ls -la"',
)
@middleware(middleware=PackageSuiteMiddleware)
@command(
    type=COMMAND_TYPE_ADDON,
    description="Execute a shell command on all packages of the suite.",
    tags=[
        DomainTag.PACKAGE,
        EffectTag.WRITE,
        AudienceTag.AGENT_SAFE,
        ScopeTag.LOCAL,
        ScopeTag.PACKAGE,
        ScopeTag.SUITE,
    ],
)
def package__suite__shell(
    context: ExecutionContext,
    command: str,
    app_workdir: FrameworkPackageSuiteWorkdir,
) -> None:
    from wexample_helpers.helpers.shell import shell_split_cmd

    app_workdir.packages_execute_shell(cmd=shell_split_cmd(command))
