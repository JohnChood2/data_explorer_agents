# Data Explorer Agents: Project Overview

## Summary

Data Explorer Agents is an open-source API that lets an astronomer point an AI agent at a large sky-survey catalog using a plain-language goal. The agent turns the goal into database queries, runs them, scores what comes back, and returns a short ranked list of candidate objects. Each candidate comes with the reason it was flagged. The researcher reviews the 50 objects worth a closer look instead of the 50 million that are not.

## Project goals

**The problem.** Modern surveys produce far more data than people can inspect. Catalogs from Gaia, SDSS, ZTF, and the Rubin Observatory's LSST hold hundreds of millions to billions of objects, each with many measurements. Most objects are ordinary. The rare ones are easy to miss: a star that suddenly brightens, a galaxy with an odd shape, a source whose colors do not match its type. Today researchers find them by writing queries by hand, plotting results, and scanning them by eye. A single question can take days or weeks, and most of that time goes to ruling objects out.

**The approach.** A researcher submits a goal, for example "find variable stars in this field whose light curves don't match known classes". The agent plans the queries, runs them against the dataset, scores the results, and returns a ranked list with explanations.

**What "interesting" means.** There is no single definition, so the researcher sets it. A goal can ask for outliers in general, for objects matching a description, or for objects that match no known class. Feedback on past runs sharpens the scoring over time. The system flags and explains. The researcher decides.

**How we will know it works.**
- A researcher can submit a goal and receive a useful ranked list in hours instead of weeks.
- Known interesting objects from published papers appear near the top when the agent is tested on data where the answers are already known.

## Current status

A working prototype runs as four small services: a search UI, a backend, an AI server, and a database service. The AI server runs a LangGraph workflow that calls the database through an MCP (Model Context Protocol) tool. The database currently holds a small in-memory sample catalog. The next stages are connecting real survey data, adding the query-writing and scoring models, and deploying the services beyond a single laptop.

## How we plan to use ACCESS resources

*Fill in the bracketed values once the target resources are chosen.*

1. **Hosting the services.** Each service (UI, backend, AI server, database/MCP server) runs as its own container. We need a platform that can run a small set of long-lived containers, ideally with Kubernetes or container support, and a public endpoint for the API. Estimated need: [N] cores and [N] GB memory continuously.
2. **Storing survey data.** We will keep subsets of Gaia, SDSS, ZTF, and, as it becomes available, LSST catalogs in columnar formats such as Parquet, with an object-store or shared-filesystem interface. Estimated need: [N] TB to start, growing as more catalogs are added.
3. **Serving queries.** A query engine (DuckDB, or a database such as PostgreSQL with spatial indexing) serves the agent's queries. It needs fast storage and enough memory to scan large catalogs in a reasonable time.
4. **Scoring and batch analysis.** Candidate scoring and light-curve analysis run as batch jobs that can fan out across many cores. Estimated need: [N] core-hours per month.
5. **Language models.** The agent needs a language model to write queries and explain results. We plan to evaluate open-weight models served on GPU nodes with a standard inference server, so the project does not depend on a paid external API. Estimated need: [N] GPU-hours per month, [GPU type and memory].
6. **Evaluation.** We will replay known objects from published papers against the agent to measure whether they rank near the top. This needs the same compute as normal runs plus storage for the test sets.
7. **Logging.** Basic request and error logs from all services, kept for debugging and for measuring run times.

We are starting with a small allocation to confirm the architecture and size the real requirement, and expect to request more as the data and user base grow.

## Software packages

**Already used in the prototype (Python 3.12+):**

| Package | Purpose |
| --- | --- |
| FastAPI, Uvicorn, Pydantic | Web services and request validation |
| httpx | HTTP calls between services |
| LangChain, LangGraph | Agent workflow and orchestration |
| mcp, langchain-mcp-adapters | Model Context Protocol server and client for the database tool |
| PyYAML | Configuration |

**Planned:**

| Package | Purpose |
| --- | --- |
| Astropy, Astroquery | Astronomy data handling and survey access |
| NumPy, SciPy, pandas, PyArrow | Numerical work and columnar data |
| DuckDB or PostgreSQL | Catalog queries |
| scikit-learn | Outlier and anomaly scoring |
| An open-weight LLM and an inference server such as vLLM | Query writing and explanations |
| Docker, Kubernetes | Containerized deployment |
| uv | Python environment and dependency management |

## Access and openness

The code is developed in the open on GitHub: https://github.com/JohnChood2/data_explorer_agents. Researchers interact with the system through a documented HTTP API and a simple web search page.

## Contact

John C. Hood II, University of Chicago
