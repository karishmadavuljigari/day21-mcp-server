

# Day 21 - HR Knowledge MCP Server



## 1. Project Overview



This project implements a Model Context Protocol (MCP) server that connects an MCP client to an existing HR Policy and Leave Assistant application.



The MCP server exposes tools that allow an authenticated employee to search HR policies and submit a support ticket that requires explicit human approval.



## 2. Architecture



The system contains three main components:



1. MCP Client

   - Collects employee login credentials.

   - Authenticates with the HR application.

   - Connects to the MCP server.

   - Sends HR policy questions.

   - Handles human confirmation requests.



2. MCP Server

   - Authenticates MCP clients using a dedicated API key.

   - Exposes the `ping`, `search_knowledge`, and `create_ticket` tools.

   - Forwards HR policy questions to the existing HR API.

   - Uses MCP elicitation to request human approval before creating a ticket.



3. Existing HR Application

   - Authenticates employees.

   - Issues HR access tokens.

   - Searches HR policy documents.

   - Enforces employee role permissions.

   - Returns answers with policy citations.



## 3. Communication Flow



### HR Policy Search



1. The client authenticates with the HR application.

2. The HR application returns an HR access token.

3. The client connects to the MCP server using its MCP API key.

4. The client sends the HR token separately in the `X-HR-Authorization` header.

5. The MCP server calls the HR policy API.

6. The HR application validates the HR token and permissions.

7. The client receives the policy answer and citations.



### Human-Approved Ticket Creation



1. The client submits a ticket title and description.

2. The MCP server validates the ticket details using Pydantic.

3. The server calls `ctx.elicit()` to request human confirmation.

4. The client displays the ticket details and asks the human to approve or decline.

5. The server creates a local demonstration ticket only after explicit approval.

6. Decline, cancellation, invalid input, or elicitation failure results in no ticket creation.



## 4. Security Controls



- MCP authentication uses a dedicated API key.

- HR authentication uses a separate HR access token.

- The HR token is not used as the MCP API key.

- Ticket titles and descriptions are validated.

- Human approval is required before ticket creation.

- Only an explicit Boolean approval is accepted.

- Declined or cancelled requests do not create tickets.

- HR policy access permissions are enforced by the existing HR application.



## 5. Technology Stack



- Python 3.12

- MCP SDK

- FastAPI-based HR application

- HTTPX

- Pydantic

- Pytest

- Ruff

- Streamable HTTP transport



## 6. Current Limitations



- Ticket records are stored in memory and disappear when the MCP server stops.

- Tickets are demonstration records, not real helpdesk records.

- The MCP API-key authentication implementation is intended for local demonstration, not production OAuth deployment.
