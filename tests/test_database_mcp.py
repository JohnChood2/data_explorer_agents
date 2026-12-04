import json
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from data_explorer_agents.database.app import mcp


async def test_tools_are_exposed():
    names = {tool.name for tool in await mcp.list_tools()}
    assert names == {"query", "list_datasets"}


async def test_query_tool_returns_matching_rows():
    _, structured = await mcp.call_tool("query", {"question": "Which datasets contain galaxies?"})
    assert [row["id"] for row in structured["rows"]] == ["sdss-galaxies"]


async def test_query_tool_returns_no_rows_when_nothing_matches():
    _, structured = await mcp.call_tool("query", {"question": "Where are the volcanoes?"})
    assert structured["rows"] == []


async def test_list_datasets_tool_returns_every_dataset():
    _, structured = await mcp.call_tool("list_datasets", {})
    assert len(structured["result"]) == 3


async def test_catalog_resource_lists_every_dataset():
    uris = {str(resource.uri) for resource in await mcp.list_resources()}
    assert uris == {"catalog://datasets"}
    contents = list(await mcp.read_resource("catalog://datasets"))
    assert len(json.loads(contents[0].content)) == 3


async def test_stdio_server_answers_a_client():
    params = StdioServerParameters(
        command=sys.executable, args=["-m", "data_explorer_agents.database.mcp_stdio"]
    )
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = await session.list_tools()
            assert {tool.name for tool in tools.tools} == {"query", "list_datasets"}
            result = await session.call_tool("query", {"question": "exoplanets"})
            assert result.structuredContent["rows"][0]["id"] == "kepler-exoplanets"
