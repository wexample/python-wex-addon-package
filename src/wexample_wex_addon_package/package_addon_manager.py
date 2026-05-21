from __future__ import annotations

from typing import Any

from wexample_helpers.decorator.base_class import base_class
from wexample_wex_addon_app.app_addon_manager import AppAddonManager


@base_class
class PackageAddonManager(AppAddonManager):
    @classmethod
    def get_package_module(cls) -> Any:
        import wexample_wex_addon_package

        return wexample_wex_addon_package
