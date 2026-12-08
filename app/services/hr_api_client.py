import httpx


class HRAPIClient:
    """Client for communicating with the existing HR application."""

    def __init__(self, base_url: str = "http://127.0.0.1:8000"):
        self.base_url = base_url.rstrip("/")

    async def search_policy(
        self,
        question: str,
        access_token: str,
    ) -> dict:
        """Search HR policies using the authenticated HR API."""

        headers = {
            "Authorization": f"Bearer {access_token}"
        }

        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                f"{self.base_url}/policies/ask",
                json={"question": question},
                headers=headers,
            )

            response.raise_for_status()
            return response.json()