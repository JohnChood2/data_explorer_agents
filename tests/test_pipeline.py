import httpx

from data_explorer_agents.agents import ExplorerContext, explorer_graph
from data_explorer_agents.ai.app import app as ai_app
from data_explorer_agents.utils.config import config


async def test_graph_returns_rows_and_no_analysis(database_url):
    output = await explorer_graph.ainvoke(
        {"question": "Which datasets contain galaxies?"},
        context=ExplorerContext(database_url=database_url),
    )
    assert [row["id"] for row in output["rows"]] == ["sdss-galaxies"]
    assert "result" not in output


async def test_ask_returns_question_and_rows_only(database_url, monkeypatch):
    monkeypatch.setattr(config.ai, "database_url", database_url)
    transport = httpx.ASGITransport(app=ai_app)
    async with httpx.AsyncClient(transport=transport, base_url="http://ai") as client:
        response = await client.post("/ask", json={"question": "exoplanets"})
    assert response.status_code == 200
    body = response.json()
    assert set(body) == {"question", "rows"}
    assert body["rows"][0]["id"] == "kepler-exoplanets"


async def test_ask_gives_a_specific_error_when_the_database_is_down(closed_url, monkeypatch):
    monkeypatch.setattr(config.ai, "database_url", closed_url)
    transport = httpx.ASGITransport(app=ai_app)
    async with httpx.AsyncClient(transport=transport, base_url="http://ai") as client:
        response = await client.post("/ask", json={"question": "galaxies"})
    assert response.status_code == 502
    assert "database unreachable at" in response.json()["detail"]
