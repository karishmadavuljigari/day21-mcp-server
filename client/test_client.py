
import asyncio
import getpass
import os

import httpx
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client
from mcp.types import ElicitResult

HR_API_URL = "http://127.0.0.1:8000"
MCP_SERVER_URL = "http://127.0.0.1:8001/mcp"

async def handle_elicitation(context, params):
    """Ask the human to approve or decline ticket creation."""

    print("\n--- HUMAN CONFIRMATION REQUIRED ---")
    print(params.message)

    if params.mode != "form":
        print("Unsupported elicitation mode. Cancelling.")
        return ElicitResult(action="cancel")

    choice = input(
        "Type YES to approve or NO to decline: "
    ).strip().upper()

    if choice == "YES":
        print("Human approval received.")
        return ElicitResult(
            action="accept",
            content={"approved": True},
        )

    if choice == "NO":
        print("Ticket creation declined.")
        return ElicitResult(action="decline")

    print("Invalid response. Cancelling for safety.")
    return ElicitResult(action="cancel")


async def main():
    # 1. Read the MCP API key from the environment.
    api_key = os.getenv("MCP_API_KEY")

    if not api_key:
        raise RuntimeError("MCP_API_KEY is not configured.")

    # 2. Collect employee login details.
    employee_id = input("Enter employee ID: ").strip()
    password = getpass.getpass("Enter employee password: ")

    if not employee_id or not password:
        raise ValueError("Employee ID and password are required.")

    # 3. Authenticate with the existing HR application.
    async with httpx.AsyncClient(timeout=30.0) as login_client:
        response = await login_client.post(
            f"{HR_API_URL}/auth/login",
            json={
                "employee_id": employee_id,
                "password": password,
            },
        )

        if response.status_code == 401:
            raise RuntimeError("HR login failed. Check your credentials.")

        response.raise_for_status()

        login_data = response.json()
        hr_token = login_data.get("access_token")

        if not hr_token:
            raise RuntimeError("HR login did not return an access token.")

    print("HR employee login successful.")

    # 4. Use separate credentials for MCP and HR authentication.
    headers = {
        "Authorization": f"Bearer {api_key}",
        "X-HR-Authorization": f"Bearer {hr_token}",
    }

    async with httpx.AsyncClient(
        headers=headers,
        timeout=30.0,
    ) as http_client, streamable_http_client(
        MCP_SERVER_URL,
        http_client=http_client,
    ) as (read_stream, write_stream), ClientSession(
        read_stream,
        write_stream,
        elicitation_callback=handle_elicitation,
    ) as session:

        await session.initialize()

        print("MCP connection successful.")

        # 5. Ask the employee for a policy question.
        question = input("Enter your HR policy question: ").strip()

        result = await session.call_tool(
            "search_knowledge",
            {"question": question},
        )

        print("\nHR policy search response:")
        print(result.content)
        # 6. Optionally test human-approved ticket creation.
        choice = input(
            "\nWould you like to test ticket creation? (yes/no): "
        ).strip().lower()

        if choice == "yes":
            title = input("Enter ticket title: ").strip()
            description = input("Describe the issue: ").strip()

            ticket_result = await session.call_tool(
                "create_ticket",
                {
                    "title": title,
                    "description": description,
                },
            )

            print("\nTicket creation response:")
            print(ticket_result.content)


if __name__ == "__main__":
    asyncio.run(main())
