# How the app servers work

The search bar, the backend, the AI server, and the database are separate web apps. You start each app in its own process. You send a question from the search bar to the backend. The backend sends the question to the AI server, and the AI server sends the question to the database. The matching rows come back through those same apps.

## Ports

| App | Port |
| --- | --- |
| Search bar | 8000 |
| Backend | 8001 |
| AI server | 8002 |
| Database | 8003 |

Each app is available only on 127.0.0.1, so only a program on your computer can call it. Hosts, ports, and the database URL for each app are in `src/data_explorer_agents/config.yaml`. The search bar calls the backend host and port. The backend calls the AI server host and port. The AI server calls the database URL in the `ai` section. That URL is `http://127.0.0.1:8003`.

To check that the apps are running, and that a question passes through all four, follow [How to verify the servers](HOW_TO_VERIFY_SERVERS.md).

## What each app does

The search bar is the page at `http://127.0.0.1:8000`. You type a question and submit it. The page sends the question to `POST /search` on the search bar, and the search bar sends the question to `POST /search` on the backend.

The backend is the app on port 8001. `POST /search` on the backend sends the question to `POST /ask` on the AI server. The backend returns the AI server's rows without changing them.

The AI server is the app on port 8002. `POST /ask` runs the data explorer graph. The graph calls the database MCP tool named `query`. That tool returns the matching rows, and the AI server returns them. The AI server does not call a language model and does not analyze the rows. An MCP client that wants an analysis connects to the database MCP server and does it itself. See the README.

The database is the app on port 8003. It keeps three sample datasets in memory, and it exposes them through `POST /query` and through an MCP server at `/mcp`. The MCP tool is named `query`, and it returns the same rows as `POST /query`.

- SDSS galaxies is a galaxy catalog with 120,000 rows.
- Gaia stars is a catalog of stellar positions with 1,800,000,000 rows.
- Kepler exoplanets is a catalog of confirmed exoplanets with 2,662 rows.

The database splits the question into words of at least four letters, and it ignores common words such as "which", "datasets", and "contain". A remaining word matches a row when one word starts with the first five letters of the other, using the row name and the row description. If every word is a common word, the database returns all three rows. If no word matches, the database returns no rows.

## How a question travels

The search bar calls the backend, the backend calls the AI server, and the AI server calls the database. Each app returns the question and the matching rows. A successful search response means each of those calls returned a usable result.

## How to start the apps

Run each command from the repo root, in its own terminal. Start the database first. Then start the AI server, and then start the backend. Start the search bar last, so each app can reach the app it calls.

```bash
uv run python -m data_explorer_agents.database.app
uv run python -m data_explorer_agents.ai.app
uv run python -m data_explorer_agents.backend.app
uv run python -m data_explorer_agents.ui.app
```
