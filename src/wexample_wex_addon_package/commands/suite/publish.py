from __future__ import annotations

from typing import TYPE_CHECKING

from wexample_cli.const.tags import AudienceTag, EffectTag, ScopeTag
from wexample_cli.decorator.as_sudo import as_sudo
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


@option(name="yes", type=bool, default=False, is_flag=True)
@option(name="force", type=bool, default=False, is_flag=True)
@option(name="ignore_dependencies", type=bool, default=False, is_flag=True)
@option(
    name="skip_test",
    type=bool,
    default=False,
    is_flag=True,
    description="Skip the suite-wide test phase before publishing.",
)
# Elevate upfront like app::release/publish: per-package steps (rectify,
# own/this…) run in TTY-detached subprocesses where sudo cannot prompt, so
# the whole pipeline must inherit root from the top-level process.
@as_sudo()
@middleware(middleware=PackageSuiteMiddleware)
@command(
    type=COMMAND_TYPE_ADDON,
    description="Publish all packages in the suite to package manager (npm, PyPI, packagist, etc.).",
    tags=[
        DomainTag.PACKAGE,
        EffectTag.SUBPROCESS_SPAWN,
        EffectTag.WRITE,
        AudienceTag.AGENT_SAFE,
        ScopeTag.LOCAL,
        ScopeTag.PACKAGE,
        ScopeTag.SUITE,
    ],
)
def package__suite__publish(
    context: ExecutionContext,
    app_workdir: FrameworkPackageSuiteWorkdir,
    yes: bool = False,
    force: bool = False,
    ignore_dependencies: bool = False,
    skip_test: bool = False,
) -> None:
    from wexample_helpers.helper.parallel import parallel_map
    from wexample_prompt.enums.terminal_color import TerminalColor

    from wexample_wex_addon_package.commands.suite.status import (
        _STATUS_HEADERS,
        _collect_row,
    )

    packages = app_workdir.get_ordered_packages()

    context.io.title("Suite publication status")
    rows = parallel_map(packages, _collect_row)
    context.io.table(data=rows, headers=_STATUS_HEADERS)

    if not force:
        initial_changes = app_workdir.compute_packages_to_publish()
        if not initial_changes:
            return "No packages have changes. Nothing to publish."
        context.io.log(
            f"Packages with existing changes ({len(initial_changes)}) — "
            "additional packages may publish due to version propagation:"
        )
        context.io.list([p.get_package_name() for p in initial_changes])

    if not ignore_dependencies:
        app_workdir.packages_validate_internal_dependencies_declarations()

    # Run every package's tests before publishing anything: a failure here
    # aborts with zero mutation, instead of leaving the suite half-published.
    # Packages are then released with skip_test=True — they're already covered.
    if not skip_test:
        context.io.title("Suite test run")
        app_workdir.test_run()

    context.io.log("Starting deployment...")
    context.io.indentation_up()
    progress = context.io.progress(
        total=len(packages),
        print_response=False,
        color=TerminalColor.CYAN,
    ).get_handle()

    interactive = not yes
    for package in packages:
        progress.advance(label=f"Publishing {package.get_project_name()}", step=1)
        package.release(force=force, interactive=interactive, skip_test=True)

    progress.finish(label="All packages published successfully")
