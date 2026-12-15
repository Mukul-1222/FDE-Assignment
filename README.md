# Atelier Inventory

A polished admin only D2C inventory application built for the Agentic E-Commerce Admin & Inventory assessment. It includes a working product catalog, sales sample data, human role checks, CSV import/export, prompt actions, JSON agent endpoints, and an MCP compatible HTTP endpoint.

## Run locally

Requirements: Node.js 22 or newer and Python 3.10+. Pandas is used for forecasting and Python's standard library handles `.xlsx` workbooks. No npm package install is required.

```bash
cp .env.example .env
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\python.exe -m pip install -r requirements.txt
# macOS/Linux: use .venv/bin/python -m pip install -r requirements.txt
node backend/server.js
```

Open [http://localhost:3000](http://localhost:3000). The SQLite database is created and seeded in `data/inventory.db` on first run. On Windows PowerShell, copy the template with `Copy-Item .env.example .env`. The sample credentials are for local use only; production mode seeds only the `admin` account using `ADMIN_PASSWORD`.

### Demo accounts

| Username | Password | Role |
| --- | --- | --- |
| `admin` | `admin123` | Admin: read, write, delete, export, dashboards |
| `manager` | `manager123` | Inventory Manager: read, write, export, dashboards |
| `analyst` | `analyst123` | Analyst: read, export, dashboards |

Agent API key: `demo-agent-key-change-me` for the initial local database. Pass it as `Authorization: Bearer demo-agent-key-change-me`. Use `POST /api/agent/login` to validate a key and get its agent identity and scopes. Human and agent identities are distinguished by `GET /api/me` (`kind: human` or `kind: agent`). Admins can create and revoke individually scoped keys in Settings. Default demo credentials are for local assessment use; configure secrets and a production identity provider before public deployment.

## Features

- Overview dashboard with revenue, units sold, catalog counts, low stock and category breakdown.
- Inventory search, low stock filter, add/edit stock, and CSV or Excel workbook upload/export.
- Category, availability and sort filters; keyboard shortcuts `/` for inventory search and `n` for adding a product.
- Five persisted workspace themes: Minimal light, Midnight dark, Soft sage, Quiet ocean, and Soft violet.
- Predictive demand forecasts, stockout dates, safety stock, reorder quantities, and overstock flags using Pandas daily EWMA, trend, and variability.
- Agent command center with key status, tool/API history, failures, and request duration.
- Simulated supplier procurement with forecast-driven purchase orders and delivery receiving.
- Three seeded warehouses, stock transfer requests, Admin approval, and receiving.
- What-if scenarios for demand growth, supplier delays, and price changes; operational anomaly review for stock reductions, price shifts, and sales spikes.
- Prompt based product create, lookup, rename, update, delete, low stock/sales dashboard queries, and prompt triggered import/export.
- Hashed human passwords, role checked sessions, admin managed teammates and roles, and token protected JSON/MCP routes.
- Individually scoped agent API keys that admins can create and revoke. MCP tools are filtered and authorized by each key's permissions.
- Responsive UI with agent connection details and MCP client configuration.

CSV and `.xlsx` inventory imports expect a header row containing `sku,name,category,price,stock`; `reorder_level` and `status` are optional. Existing SKUs are updated in place. The workbook reader handles the first sheet of standard `.xlsx` files. Excel export creates a workbook with the same columns. Upload examples are available as [`inventory.csv`](sample-data/inventory.csv) and [`inventory.xlsx`](sample-data/inventory.xlsx).

## API examples

```bash
curl -H "Authorization: Bearer demo-agent-key-change-me" http://localhost:3000/agent/catalog
curl -H "Authorization: Bearer demo-agent-key-change-me" http://localhost:3000/agent/inventory
curl -H "Authorization: Bearer demo-agent-key-change-me" http://localhost:3000/agent/dashboard
curl -X POST http://localhost:3000/api/agent/login -H "Content-Type: application/json" -d '{"apiKey":"demo-agent-key-change-me"}'
curl -X POST http://localhost:3000/mcp -H "Authorization: Bearer demo-agent-key-change-me" -H "Content-Type: application/json" -d '{"jsonrpc":"2.0","id":1,"method":"tools/list"}'
```

The browser interface has prompt examples. Other prompts to try: `show product AT-1001`, `list products`, `add product Linen Shorts SKU AT-2001 price 68 stock 20`, `set stock AT-1001 to 40`, `set price AT-1001 to 62`, `rename AT-1001 to Classic Oxford`, `delete product AT-2001`, `show low stock dashboard`, `export inventory to Excel`, and `upload inventory Excel`.

## Forecasting and operations modules

Forecasts use the latest 30 calendar days of sales, daily Pandas EWMA/mean, a capped trend contribution, supplier lead time, and daily sales variability. Seed sales history is intentionally sparse, so confidence is shown as low until there are more observations. Anomaly detection requires five daily observations per SKU before flagging a sales spike. Procurement suppliers and warehouse locations are simulated assessment data.

## MCP

The server exposes `POST /mcp` as a JSON-RPC endpoint with `initialize`, `tools/list`, and `tools/call`. Available tools are filtered by the agent key's scopes: `list_products` (read), `get_dashboard` (dashboard), `update_stock` (write), `get_inventory_forecast` (analytics), and `create_restock_orders` (procure). Include the agent bearer token. Example client configuration:

```json
{"mcpServers":{"atelier-inventory":{"url":"http://localhost:3000/mcp","headers":{"Authorization":"Bearer demo-agent-key-change-me"}}}}
```

For an MCP `tools/call`, send JSON-RPC with `method: "tools/call"`, `params.name`, and `params.arguments`.

## Deployment and submission

The repository includes a Dockerfile and Render Blueprint (`render.yaml`) for a demo deployment. The Blueprint generates an initial admin password and agent key; find both under the service's Environment settings after the first deploy. Log in as `admin` with the generated `ADMIN_PASSWORD`. The app listens on Render's assigned `PORT`.

The Blueprint uses an ephemeral SQLite path so it can deploy on the free web service plan. **Inventory, accounts, agent keys, and activity data can reset on restarts or deploys.** For persistent demo data, attach a Render persistent disk at `/var/data` and change `DATABASE_PATH` to `/var/data/inventory.db`; Render persistent disks require a paid web service. For production or multiple app instances, move SQLite to a managed database and add rate limiting and a production identity provider.

To create a GitHub repository, initialize and push this folder, then create a Render Blueprint from that repo:

```powershell
git init -b main
git add .
git commit -m "Prepare Atelier Inventory for deployment"
git remote add origin https://github.com/YOUR-USERNAME/atelier-inventory.git
git push -u origin main
```

Create an empty repository on GitHub first and replace the remote URL above. Then in Render, choose **New → Blueprint**, connect the GitHub repo, review the `render.yaml` service settings, and deploy. Render's Git integration supports automatic deploys from the connected repository. No GitHub remote or hosting account is configured by this project folder alone.

## Project structure

- `frontend/` — admin interface, styles, browser application.
- `backend/` — Node HTTP API, SQLite schema/seed, auth/RBAC and MCP tools.
- `mcp-server/` — MCP setup notes and client config.
- `sample-data/` — upload ready sample CSV.
- `docs/` — architecture, RBAC and repeatable setup workflow.
