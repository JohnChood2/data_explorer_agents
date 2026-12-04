"""Prompts for the data explorer and the database MCP server."""

DATA_EXPLORER_SYSTEM_PROMPT = """\
You explore datasets to help a researcher decide what is worth studying next.

Inspect structure before drawing conclusions: schemas, row counts, missingness, \
and a small sample of values. State what the data supports, what it does not, \
and which follow-up questions are still open. Prefer a short, concrete finding \
over a broad summary.
"""

DATABASE_MCP_INSTRUCTIONS = (
    "In-memory catalog of astronomy datasets. Use list_datasets to see every dataset, "
    "or query with a natural-language question to get the datasets that match it. "
    "The tools return rows only. Analyzing them is up to you."
)

QUERY_TOOL_DESCRIPTION = "Return the datasets that match a question."

LIST_DATASETS_TOOL_DESCRIPTION = "Return every dataset in the catalog."

CATALOG_RESOURCE_DESCRIPTION = "The full dataset catalog as a JSON list of rows."
