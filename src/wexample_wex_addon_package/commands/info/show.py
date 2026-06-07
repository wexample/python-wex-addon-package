from __future__ import annotations

from typing import TYPE_CHECKING

from wexample_cli.const.tags import AudienceTag, EffectTag, ScopeTag
from wexample_cli.decorator.command import command
from wexample_cli.decorator.middleware import middleware
from wexample_wex_addon_app.middleware.app_middleware import AppMiddleware
from wexample_wex_addon_app.workdir.managed_workdir import ManagedWorkdir
from wexample_wex_core.const.globals import COMMAND_TYPE_ADDON

from wexample_wex_addon_package.const.tags import DomainTag

if TYPE_CHECKING:
    from wexample_cli.context.execution_context import ExecutionContext


@middleware(middleware=AppMiddleware)
@command(
    type=COMMAND_TYPE_ADDON,
    description="Show package addon info (POC: validates app_workdir injection)",
    tags=[
        DomainTag.INTROSPECTION,
        DomainTag.PACKAGE,
        EffectTag.READ_ONLY,
        AudienceTag.AGENT_SAFE,
        ScopeTag.LOCAL,
        ScopeTag.PACKAGE,
    ],
)
def package__info__show(
    context: ExecutionContext,
    app_workdir: ManagedWorkdir,
) -> PropertiesResponse:
    from wexample_app.response.properties_response import PropertiesResponse

    return PropertiesResponse(
        kernel=context.kernel,
        title="package info",
        properties={
            "addon": "package",
            "app": str(app_workdir.get_path()),
            "app_workdir injection via AppMiddleware": "OK",
        },
    )
