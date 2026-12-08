
import hmac
import os

from mcp.server.auth.provider import AccessToken


class MCPAPIKeyVerifier:
    """Authenticate MCP clients using a dedicated API key."""

    def __init__(self):
        self.expected_key = os.getenv("MCP_API_KEY")

        if not self.expected_key or len(self.expected_key) < 32:
            raise RuntimeError(
                "MCP_API_KEY must be configured with at least 32 characters."
            )

    async def verify_token(self, token: str) -> AccessToken | None:
        """Verify the API key presented by an MCP client."""

        if not hmac.compare_digest(token, self.expected_key):
            return None

        return AccessToken(
            token=token,
            client_id="day21-local-client",
            scopes=["mcp:access"],
            resource="http://127.0.0.1:8001/mcp",
        )
