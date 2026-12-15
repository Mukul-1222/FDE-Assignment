# Architecture

```mermaid
flowchart LR
  H[Human admin] --> UI[Admin UI]
  UI -->|human session bearer token| API[Node API and prompt router]
  A[AI agent] -->|scoped agent bearer key| JSON[Agent JSON routes]
  A -->|JSON-RPC over HTTP| MCP[MCP tools endpoint]
  JSON --> API
  MCP --> API
  API --> DB[(SQLite catalog and sales)]
  API --> F[Python forecasting service]
  F --> P[Pandas EWMA, trend and variability]
  API --> PO[Supplier purchase orders]
  API --> WH[Warehouse stock and transfer approvals]
  API --> CC[Agent command and audit history]
  API --> AN[Stock, return, sales and price anomaly rules]
  UI -->|CSV and XLSX import/export| API
  UI --> ADMIN[Admin user and agent controls]
  ADMIN --> API
  API --> RBAC[Identity detection and permission checks]
  RBAC --> DB
```

The app serves the admin assets and API from one Node process. SQLite persists the seeded catalog and sample sales. The API checks human session roles or the agent key before serving protected data/actions. Prompt commands are routed through the same permission checks as direct operations. MCP exposes the inventory API capabilities as JSON-RPC tools.
