

# Security Design - Day 21 MCP Server



## 1. Authentication Layers



The system uses two separate authentication mechanisms.



### MCP Client Authentication



- The MCP client sends a dedicated API key.

- The MCP server verifies the key using `MCPAPIKeyVerifier`.

- Token comparison uses `hmac.compare_digest()` to avoid ordinary timing-sensitive string comparison.

- The MCP API key grants the client access to the MCP server.



### HR Employee Authentication



- The client first logs in to the existing HR application.

- The HR application returns an employee access token.

- The client sends this token separately using the `X-HR-Authorization` header.

- The MCP server forwards the token to the HR policy API.

- The HR application validates the token and enforces employee permissions.



## 2. Why Are There Two Tokens?



The MCP API key authenticates the MCP client.



The HR access token authenticates the employee.



They serve different purposes and must not be treated as interchangeable credentials.



## 3. Human Approval Security



The `create_ticket` tool uses MCP elicitation.



- Ticket details are validated before confirmation.

- The server asks the human to review the proposed ticket.

- Only an accepted response with `approved=True` allows ticket creation.

- Decline and cancellation responses do not create tickets.

- Invalid client input is treated as cancellation.

- If elicitation fails, the tool returns an error and creates no ticket.



## 4. Demonstration Limitations



The current MCP API-key verifier is a local demonstration implementation.



It is not a complete production OAuth authorization server.



Production deployment should use an appropriate identity provider, secure token issuance, rotation and revocation, HTTPS, and managed secret storage.



The HR application remains responsible for validating HR employee tokens and enforcing HR role permissions.
