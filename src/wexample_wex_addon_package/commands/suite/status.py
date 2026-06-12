from __future__ import annotations

from typing import TYPE_CHECKING

from wexample_cli.const.tags import AudienceTag, EffectTag, ScopeTag
from wexample_cli.decorator.command import command
from wexample_cli.decorator.middleware import middleware
from wexample_cli.decorator.screenable import screenable
from wexample_helpers.helpers.parallel import parallel_map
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
    from wexample_wex_addon_app.workdir.repo_workdir import RepoWorkdir

_BUMP_STYLE: dict[str, tuple[str, str]] = {
    "major": ("major", "@red{major}"),
    "intermediate": ("minor", "@yellow{minor}"),
    "minor": ("patch", "@cyan{patch}"),
}


@screenable(interval=2.0)
@middleware(middleware=PackageSuiteMiddleware)
@command(
    type=COMMAND_TYPE_ADDON,
    description="Show the publication status of each package in the suite: whether it needs a bump and what version type.",
    tags=[
        DomainTag.PACKAGE,
        EffectTag.READ_ONLY,
        AudienceTag.AGENT_SAFE,
        ScopeTag.LOCAL,
        ScopeTag.PACKAGE,
        ScopeTag.SUITE,
    ],
)
def package__suite__status(
    context: ExecutionContext,
    app_workdir: FrameworkPackageSuiteWorkdir,
) -> TableResponse:
    from wexample_app.response.table_response import TableResponse

    packages = app_workdir.get_ordered_packages()
    rows = parallel_map(packages, _collect_row)

    return TableResponse(
        kernel=context.kernel,
        content=rows,
        headers=["Package", "Version", "Bump", "Status", "Tests", "Coverage"],
    )


def _collect_row(package: RepoWorkdir) -> list[str]:
    has_changes = package.has_changes_since_last_publication_tag()
    if has_changes:
        bump_type = package.classify_version_bump()
        _, bump_colored = _BUMP_STYLE.get(bump_type, (bump_type, bump_type))
        status = "@yellow{to publish}"
    else:
        bump_colored = "-"
        status = "@green{up to date}"

    return [
        package.get_package_name(),
        package.get_setup_version(),
        bump_colored,
        status,
        _format_tests(package),
        _format_coverage(package),
    ]


def _format_coverage(package: RepoWorkdir) -> str:
    percent_value = package.get_config().search("test.coverage.last_report.percent")
    if percent_value.is_none():
        return "-"

    percent = percent_value.get_float(type_check=False)
    color = "green" if percent >= 80 else "yellow" if percent >= 50 else "red"
    return f"@{color}{{{percent:.0f}%}}"


def _format_tests(package: RepoWorkdir) -> str:
    count = package.count_tests()
    return str(count) if count else "-"
