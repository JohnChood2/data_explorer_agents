"""Database MCP server over stdio, for MCP clients that launch it as a command.

Run from the repo root:

    uv run python -m data_explorer_agents.database.mcp_stdio

The tools and resources are the same as the HTTP server at ``/mcp``.
"""

from __future__ import annotations

import logging

from data_explorer_agents.database.app import mcp


def main() -> None:
    # stdout carries the protocol, so log to stderr only.
    logging.basicConfig(level=logging.INFO, format="%(name)s: %(message)s")
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
