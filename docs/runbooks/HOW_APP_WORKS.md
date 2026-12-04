# How the app works

You type a question in the search bar. The search bar sends it to the backend, and the backend sends it to the AI server. The AI server then asks the database, and the result comes back through those same apps. Ports, startup commands, and the checks for this flow are in [How the app servers work](HOW_THE_APP_SERVERS_WORK.md) and [How to verify the servers](HOW_TO_VERIFY_SERVERS.md).

## High-level flow

The search bar is the page on port 8000. The backend is on port 8001, the AI server is on port 8002, and the database is on port 8003. The response is the matching rows. No app writes a summary of them. A person or an MCP client reads the rows and does the analysis.

The AI server does not call the database with `POST /query`. It calls the database tool named `query` on the MCP server at `/mcp`. MCP is the protocol the AI server uses to call that tool. The tool returns the same rows that `POST /query` would return.

```mermaid
sequenceDiagram
    actor You
    participant Search as Search bar
    participant Backend
    participant AI as AI server
    participant DB as Database

    You->>Search: Submit a question
    Search->>Backend: POST /search
    Backend->>AI: POST /ask
    AI->>DB: MCP query tool
    DB-->>AI: Matching rows
    AI-->>Backend: Matching rows
    Backend-->>Search: Same rows
    Search-->>You: Same rows
```

## AI agent graph

`POST /ask` on the AI server runs one graph, `explorer_graph`. The graph is a fixed sequence. It does not call a language model, and it does not analyze the rows. One step is a stub for a later model call, and the query step is the only step that calls another app.

`read_question` keeps the question that arrived with the request. `question_to_query` is the stub for the model call that will write a database query from the table schemas and the example queries. Today that stub checks that those lists exist, and then it sends the question on unchanged. `run_query` calls the database `query` tool and copies the returned rows into the graph state. The graph ends there, and the rows are its output.

```mermaid
flowchart TD
    startNode([Start]) --> readQuestion[read_question]
    readQuestion --> questionToQuery[question_to_query]
    questionToQuery --> runQuery[run_query]
    runQuery --> endNode([End])
    runQuery -.-> queryTool[Database MCP query tool]
```
