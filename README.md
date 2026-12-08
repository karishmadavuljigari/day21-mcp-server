

\# Day 21 - HR Knowledge MCP Server



\## 1. Project Overview



This project implements a Model Context Protocol (MCP) server that connects an MCP client to an existing HR Policy and Leave Assistant application.



The server provides three tools:



\- `ping` - Checks MCP server connectivity.

\- `search\_knowledge` - Searches HR policies through the existing HR API.

\- `create\_ticket` - Creates a local demonstration support ticket after explicit human approval.



\## 2. Architecture



The project contains three components:



1\. \*\*MCP Client\*\* - Authenticates the employee, connects to the MCP server, and handles human confirmation.

2\. \*\*MCP Server\*\* - Authenticates MCP clients, exposes tools, and communicates with the HR API.

3\. \*\*HR Application\*\* - Authenticates employees, enforces permissions, and returns policy answers with citations.



See \[Architecture Documentation](docs/architecture.md).



See \[Security Documentation](docs/security.md).



\## 3. Technology Stack



\- Python 3.12

\- Model Context Protocol (MCP) SDK

\- FastAPI-based HR application

\- HTTPX

\- Pydantic

\- Pytest

\- Ruff

\- Streamable HTTP transport



\## 4. Prerequisites



\- Python 3.12 or compatible version

\- Existing HR Policy and Leave Assistant project

\- HR API running locally on port `8000`

\- A valid HR employee account

\- A dedicated MCP API key



\## 5. Project Setup



Open a terminal in the project directory.



Create a virtual environment:



```cmd

python -m venv .venv

```



Activate it on Windows:



```cmd

.venv\\Scripts\\activate

```



Install project dependencies:



```cmd

python -m pip install -r requirements.txt

```



Configure the required environment variable `MCP\_API\_KEY` with a secure random value of at least 32 characters.



Do not commit API keys or other secrets to Git.



\## 6. Running the Application



\### Step 1: Start the HR API



Start the existing HR Policy and Leave Assistant API on:



`http://127.0.0.1:8000`



\### Step 2: Start the MCP Server



In the Day 21 project terminal:



```cmd

python -m app.server

```



The MCP server listens on:



`http://127.0.0.1:8001/mcp`



\### Step 3: Run the MCP Client



Open another terminal, activate the Day 21 virtual environment, and run:



```cmd

python client/test\_client.py

```



The client will request HR login credentials and the MCP API key.



\## 7. Human Approval Workflow



The `create\_ticket` tool uses MCP elicitation to request explicit human approval.



\- `YES` - Accepts the request and creates a local demonstration ticket.

\- `NO` - Declines the request.

\- Any other response - Cancels the request.



A ticket is created only after explicit approval.



\## 8. Testing and Code Quality



Run automated tests:



```cmd

python -m pytest -v

```



Run Ruff checks:



```cmd

python -m ruff check .

```



\## 9. Current Limitations



\- Ticket records are stored in memory and disappear when the MCP server stops.

\- Tickets are demonstration records, not real helpdesk records.

\- The MCP API-key verifier is designed for local demonstration, not production OAuth deployment.

\- The HR application remains responsible for employee authentication and role-based authorization.



\## 10. Security Notes



\- Keep MCP API keys and HR access tokens secret.

\- Never commit `.env` files or credentials.

\- Use HTTPS and production-grade authentication when deploying outside a local demonstration environment.
