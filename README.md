# data_explorer_agents

Agents designed to explore large datasets to help guide research projects.

The project serves a dataset catalog through an MCP (Model Context Protocol) server. An MCP client such as Claude Code connects to that server, retrieves data with its tools, and does the analysis itself. The repo also has a small search page, backend, and AI server that use the same MCP server.

## Architecture

Earlier versions of this project ended with a language-model step inside the AI server. That step turned the retrieved rows into a human-readable result. **That step has been removed.** The AI server now stops at the rows. The analysis moved out to whatever connects to the MCP server, which can be a person at the search page or an MCP client with its own model.

```mermaid
flowchart LR
    subgraph Clients
        Page["Search page<br/>(browser)"]
        MCPClient["MCP client<br/>e.g. Claude Code"]
    end

    subgraph Service["data_explorer_agents"]
        UI["ui :8000"]
        Backend["backend :8001"]
        AI["ai :8002<br/>read question, write query, run query"]
        subgraph DB["database :8003"]
            MCP["MCP server /mcp<br/>tools: query, list_datasets<br/>resource: catalog://datasets"]
            Catalog[("Dataset catalog")]
        end
    end

    Page --> UI --> Backend --> AI -->|MCP query tool| MCP
    MCPClient -->|MCP over HTTP or stdio| MCP
    MCP --> Catalog
```

| App | Port | Job |
| --- | --- | --- |
| ui | 8000 | Serves the search page and forwards questions to the backend |
| backend | 8001 | Forwards questions to the AI server |
| ai | 8002 | Runs a LangGraph graph that calls the database MCP `query` tool and returns the rows |
| database | 8003 | Holds the catalog and serves it over HTTP (`POST /query`) and over MCP (`/mcp`) |

The MCP server is the integration point. The other three apps are one way to use it.

### What the MCP server exposes

| Name | Kind | Returns |
| --- | --- | --- |
| `query` | tool | Datasets matching a natural-language `question` |
| `list_datasets` | tool | Every dataset in the catalog |
| `catalog://datasets` | resource | The full catalog as JSON |

The catalog is three sample datasets held in memory: SDSS galaxies, Gaia stars, and Kepler exoplanets. All of these only read data.

The MCP endpoint has **no authentication**. Run it on localhost, or reach it through a port-forward or a private network. Do not put it on the public internet as it is.

## Setup

You need [uv](https://docs.astral.sh/uv/) and Python 3.12 or newer.

```bash
uv sync
```

Run every command from the repo root.

## Run locally

Start each app in its own terminal. Start the database first, and the search bar last.

```bash
uv run python -m data_explorer_agents.database.app
uv run python -m data_explorer_agents.ai.app
uv run python -m data_explorer_agents.backend.app
uv run python -m data_explorer_agents.ui.app
```

Check that each app is up, and that a question passes through all four, by following [How to verify the servers](docs/runbooks/HOW_TO_VERIFY_SERVERS.md). To use only the MCP server, start the database and nothing else.

Hosts, ports, and database URLs are in [config.yaml](src/data_explorer_agents/config.yaml). Any value can be overridden with an environment variable:

| Variable | Meaning |
| --- | --- |
| `DATA_EXPLORER_<APP>_HOST` | Address the app listens on |
| `DATA_EXPLORER_<APP>_PORT` | Port the app listens on |
| `DATA_EXPLORER_<APP>_DATABASE_URL` | Database address the app calls |
| `DATA_EXPLORER_<APP>_BASE_URL` | Address other apps use to reach this app. Defaults to `http://<host>:<port>` |
| `DATA_EXPLORER_CONFIG` | Path to a different config YAML |

`<APP>` is `UI`, `BACKEND`, `AI`, or `DATABASE`. For example, `DATA_EXPLORER_AI_PORT=9002`.

## Connect an MCP client

### Over HTTP

Start the database app, then give the client this endpoint. Keep the trailing slash.

```text
http://127.0.0.1:8003/mcp/
```

The transport is streamable HTTP, and the server is stateless. For Claude Code:

```bash
claude mcp add --transport http --scope project database http://127.0.0.1:8003/mcp/
```

This writes a `.mcp.json` file in the repo, and the repo already has one with the same entry. Check the connection with `claude mcp list`, or `/mcp` inside a session.

For other MCP clients that read a JSON config, the entry is the same as the one in [.mcp.json](.mcp.json):

```json
{
  "mcpServers": {
    "database": { "type": "http", "url": "http://127.0.0.1:8003/mcp/" }
  }
}
```

### Over stdio

Use stdio when the client should launch the server itself, so you don't start the database app by hand. Use an absolute path to the repo:

```bash
claude mcp add --transport stdio database -- uv run --directory /absolute/path/to/data_explorer_agents python -m data_explorer_agents.database.mcp_stdio
```

Pass environment variables with `--env KEY=value` before the name, for example `--env DATA_EXPLORER_CONFIG=/path/to/config.yaml`. The stdio server prints logs to stderr only, because stdout carries the protocol.

### Try it

In Claude Code, ask something that needs the tool:

> Use the database MCP server to find which datasets contain galaxies, and tell me which one is largest.

Claude calls `mcp__database__query`, and then does the comparison itself. That is the analysis the AI server no longer does.

## Tests

```bash
uv run pytest
```

The tests start the database app on a free port and cover the MCP tools, the resource, the stdio server, the AI server, the config overrides, and the database error messages.

## Container and Kubernetes

One image runs all four apps. The default command starts the database. Each Kubernetes Deployment overrides the command to run its own app.

```bash
docker build -t data-explorer-agents:0.1.0 .
docker run --rm -p 8003:8003 data-explorer-agents:0.1.0
```

The image uses a multi-stage build, installs only the locked dependencies, runs as a non-root user (UID 10001), and starts Python directly as PID 1, so it gets `SIGTERM` and shuts down cleanly. Every app answers `GET /health`.

The manifests are in [k8s/](k8s/):

| File | Contents |
| --- | --- |
| `namespace.yaml` | The `data-explorer` namespace |
| `configmap.yaml` | Non-secret settings: how the apps reach each other by Service name |
| `secret.example.yaml` | A template for secrets. The apps need none today, and it is not applied by default |
| `database.yaml`, `ai.yaml`, `backend.yaml`, `ui.yaml` | A Deployment and a Service for each app |
| `kustomization.yaml` | Ties them together and sets the image tag |

Each Deployment has resource requests and limits, readiness and liveness probes on `/health`, a read-only root filesystem, dropped capabilities, and no service account token.

To deploy, build and push the image, then set `images` in [k8s/kustomization.yaml](k8s/kustomization.yaml) to its name and tag (add `newName:` for a registry path). Then apply:

```bash
kubectl apply -k k8s
```

Secrets are read from a Secret named `data-explorer-secrets`, which each Deployment lists as optional. Create it with `kubectl -n data-explorer create secret generic data-explorer-secrets --from-literal=NAME=value` when an app needs one. Do not commit real values.

To connect Claude Code to the MCP server in the cluster, forward the database Service to your machine, and then use the HTTP endpoint above:

```bash
kubectl -n data-explorer port-forward svc/database 8003:8003
```

The manifests have no Ingress, because the MCP endpoint has no authentication. Add authentication before you expose it outside the cluster.

## More documentation

- [How the app works](docs/runbooks/HOW_APP_WORKS.md)
- [How the app servers work](docs/runbooks/HOW_THE_APP_SERVERS_WORK.md)
- [How to verify the servers](docs/runbooks/HOW_TO_VERIFY_SERVERS.md)
