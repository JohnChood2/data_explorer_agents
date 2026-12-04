import httpx
import pytest

from data_explorer_agents.agents import (
    ExplorerContext,
    ExplorerError,
    _describe_failure,
    _unwrap_errors,
    explorer_graph,
)


def test_unwrap_errors_returns_a_plain_exception_as_is():
    error = ValueError("x")
    assert _unwrap_errors(error) == [error]


def test_unwrap_errors_flattens_nested_groups():
    first, second = ValueError("a"), KeyError("b")
    group = ExceptionGroup("outer", [ExceptionGroup("inner", [first]), second])
    assert _unwrap_errors(group) == [first, second]


def test_describe_failure_names_an_unreachable_database():
    group = ExceptionGroup("tg", [httpx.ConnectError("refused")])
    message = _describe_failure(group, "http://db/mcp/")
    assert "unreachable at http://db/mcp/" in message


def test_describe_failure_names_a_timeout():
    assert "timed out" in _describe_failure(httpx.ReadTimeout("slow"), "http://db/mcp/")


def test_describe_failure_names_the_http_status():
    request = httpx.Request("POST", "http://db/mcp/")
    error = httpx.HTTPStatusError("bad", request=request, response=httpx.Response(503, request=request))
    assert "HTTP 503" in _describe_failure(error, "http://db/mcp/")


def test_describe_failure_falls_back_to_the_error_type():
    assert "(RuntimeError): boom" in _describe_failure(RuntimeError("boom"), "http://db/mcp/")


async def test_graph_reports_an_unreachable_database(closed_url):
    with pytest.raises(ExplorerError, match="database unreachable at"):
        await explorer_graph.ainvoke(
            {"question": "galaxies"}, context=ExplorerContext(database_url=closed_url)
        )
