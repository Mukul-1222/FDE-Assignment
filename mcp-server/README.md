# MCP endpoint

The Node backend serves the authenticated MCP JSON-RPC endpoint at `POST /mcp`. Start it from the repository root with `node backend/server.js`. Send `Authorization: Bearer <AGENT_API_KEY>`.

Supported calls: `initialize`, `tools/list`, and `tools/call` for `list_products`, `get_dashboard`, `update_stock`, `get_inventory_forecast`, and `create_restock_orders`. Tools are listed and callable only when the authenticated key has the matching scope. Admins issue named keys with read, write, export, dashboard, analytics, procure, and warehouse scopes in Settings, and can adjust or revoke them there. The browser's Agent access screen displays the initial agent configuration. See the root README for a JSON-RPC example and local credentials.
