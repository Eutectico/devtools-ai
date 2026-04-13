"""License management and validation."""
from enum import Enum
from typing import Optional
import httpx


class LicenseTier(Enum):
    """License tier levels."""
    FREE = "free"
    PRO = "pro"


class LicenseManager:
    """Manages license validation and storage."""

    GUMROAD_API_URL = "https://api.gumroad.com/v2/licenses/verify"
    GUMROAD_PRODUCT_ID = "U11UdSzkM8BSCEZwZnquTg=="

    def __init__(self, product_id: str = None):
        """Initialize LicenseManager.

        Args:
            product_id: Gumroad product ID (defaults to GUMROAD_PRODUCT_ID)
        """
        self.product_id = product_id or self.GUMROAD_PRODUCT_ID

    def validate_license(self, license_key: str) -> LicenseTier:
        """Validate license key via Gumroad API.

        Args:
            license_key: License key to validate

        Returns:
            LicenseTier (FREE or PRO)
        """
        try:
            with httpx.Client(timeout=10.0) as client:
                response = client.post(
                    self.GUMROAD_API_URL,
                    data={
                        "product_id": self.product_id,
                        "license_key": license_key,
                        "increment_uses_count": "false",
                    }
                )

                response.raise_for_status()
                data = response.json()

                if not data.get("success"):
                    return LicenseTier.FREE

                purchase = data.get("purchase", {})

                if purchase.get("refunded") or purchase.get("chargebacked"):
                    return LicenseTier.FREE

                return LicenseTier.PRO

        except Exception:
            return LicenseTier.FREE

    def check_tool_access(self, tool_name: str, tier: LicenseTier) -> bool:
        """Check if license tier has access to tool.

        Args:
            tool_name: Name of tool (commit, review, etc.)
            tier: Current license tier

        Returns:
            True if has access, False otherwise
        """
        free_tools = {"commit", "explain", "doc"}

        if tier == LicenseTier.PRO:
            return True

        return tool_name in free_tools
