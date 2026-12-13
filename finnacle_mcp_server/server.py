"""FinnacleDesk's MCP server, built with FastMCP.

Each @mcp.tool() function becomes a tool the AI model can ask for. The model sees
the tool's name, its description (the docstring) and its inputs (the parameters),
so write the description for the model: what the tool returns, and in what format.
"""

import csv
import json
import logging
from typing import Annotated

from dotenv import load_dotenv
from mcp.server.fastmcp import Context, FastMCP
from pydantic import BaseModel, Field

import handbook_search

load_dotenv()  # this server runs in its own process, so it loads .env itself
logger = logging.getLogger(__name__)

mcp = FastMCP("finnacle")


def asker_id_from(ctx: Context) -> str | None:
    """Who is asking. The desk puts it in the request's _meta; the model never sees it.

    _meta is an object, not a dictionary, so read it with getattr().
    """
    return getattr(ctx.request_context.meta, "asker_id", None)


class SearchHandbookInput(BaseModel):
    """The checked input of search_handbook."""
    question: str = Field(min_length=1, max_length=500)


@mcp.tool()
def search_handbook(
    question: Annotated[str, Field(min_length=1, max_length=500,
                                   description="The Finance policy question, as plain text of 1 to 500 characters.")],
    ctx: Context,
) -> str:
    """Search the FinWorks Finance Policy handbook.

    Input: question, plain text of 1 to 500 characters, for example "What is the meal limit for Grade 3?".
    Returns: a JSON list of up to 5 passages, best match first. Each passage has rule_id
    (for example FIN-001), title, text, source, and score (0 to 1). Cite rule IDs only from these passages.
    """
    logger.info("search_handbook called by %s", asker_id_from(ctx))
    checked = SearchHandbookInput(question=question)
    return json.dumps(handbook_search.search(checked.question), ensure_ascii=False)


# Module 3a: add the get_my_expense_claims tool below this line.


class GetMyClaimsInput(BaseModel):
    """The checked input of get_my_expense_claims."""
    pass


@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """Get the expense claims of the employee who is asking.

    Input: None. The tool takes no parameters.
    
    Returns: a JSON array of expense claims for the authenticated employee, sorted by expense_date 
    descending (newest first). Each claim has these fields:
    - claim_id: the claim identifier (e.g., "EXP-0033")
    - employee_id: the employee who filed the claim
    - expense_date: date of the expense in YYYY-MM-DD format
    - vendor: where the expense was incurred
    - category: expense category (e.g., "meal", "local_conveyance", "client_entertainment")
    - amount: expense amount in rupees (numeric)
    - status: approval status (e.g., "pending", "approved")
    - decided_by: who approved/rejected the claim (may be empty for pending claims)
    - submitted_on: date the claim was submitted in YYYY-MM-DD format
    
    Returns only the claims belonging to the authenticated employee. If the employee has no claims,
    returns an empty array.
    """
    # Step 4: Check for authenticated asker
    asker_id = asker_id_from(ctx)
    if asker_id is None:
        raise ValueError("Authentication required: Missing asker_id in request metadata")
    
    # Step 5: Log the tool call
    logger.info("get_my_expense_claims called by %s", asker_id)
    
    # Step 6: Read and filter the claims CSV
    claims = []
    with open("data/expense_claims.csv", "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row["employee_id"] == asker_id:
                # Step 7: Convert amount to int (whole rupees)
                claim = dict(row)
                claim["amount"] = int(claim["amount"])
                claims.append(claim)
    
    # Step 7: Sort by expense_date descending (newest first)
    claims = sorted(claims, key=lambda c: c["expense_date"], reverse=True)
    
    # Step 8: Return JSON
    return json.dumps(claims, ensure_ascii=False)

