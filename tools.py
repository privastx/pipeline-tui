from langchain_core.tools import tool

from api.client import api


@tool
def search_accounts(query: str) -> str:
    """Search accounts by name or industry. Returns matching accounts as JSON."""
    import json
    result = api.sync_get_accounts(search=query)
    return json.dumps(result)


@tool
def get_account(account_id: str) -> str:
    """Get a single account by ID. Returns account details as JSON."""
    import json
    result = api.sync_get_account(account_id)
    return json.dumps(result)


@tool
def list_accounts(limit: int = 50) -> str:
    """List all accounts. Returns accounts as JSON array."""
    import json
    result = api.sync_get_accounts(limit=limit)
    return json.dumps(result)


@tool
def list_opportunities(stage: str = None) -> str:
    """List opportunities, optionally filtered by stage (qualification, presentation, proposal, contracting, closed_won). Returns opportunities as JSON."""
    import json
    result = api.sync_get_opportunities(stage=stage)
    return json.dumps(result)


@tool
def get_opportunity(opportunity_id: str) -> str:
    """Get a single opportunity by ID. Returns opportunity details as JSON."""
    import json
    result = api.sync_get_opportunity(opportunity_id)
    return json.dumps(result)


@tool
def get_activities(opportunity_id: str) -> str:
    """Get all activities (notes and tasks) for an opportunity. Returns activities as JSON."""
    import json
    result = api.sync_get_activities(opportunity_id)
    return json.dumps(result)


@tool
def get_dashboard_stats() -> str:
    """Get pipeline summary: total pipeline value, deals by stage, recent activities, counts. Returns stats as JSON."""
    import json

    opportunities = api.sync_get_opportunities()
    accounts = api.sync_get_accounts(limit=50)
    activities = []

    stage_counts = {}
    total_value = 0.0
    for opp in opportunities:
        stage = opp.get("stage", "unknown")
        stage_counts[stage] = stage_counts.get(stage, 0) + 1
        value = (opp.get("totalValue") or opp.get("total_value") or opp.get("value") or opp.get("amount") or 0)
        try:
            total_value += float(value)
        except (TypeError, ValueError):
            pass

    for opp in opportunities[:5]:
        opp_id = opp.get("id") or opp.get("opportunity_id")
        if opp_id:
            try:
                opp_acts = api.sync_get_activities(opp_id)
                if isinstance(opp_acts, list):
                    for act in opp_acts[:3]:
                        act["_opp"] = opp.get("name", opp.get("opportunity_name", ""))
                        activities.append(act)
            except Exception:
                pass

    activities.sort(key=lambda x: x.get("created_at", ""), reverse=True)
    recent = activities[:10]

    stats = {
        "total_opportunities": len(opportunities),
        "total_pipeline_value": total_value,
        "deals_by_stage": stage_counts,
        "total_accounts": len(accounts),
        "recent_activities": recent,
    }
    return json.dumps(stats)


@tool
def list_contacts(account_id: str) -> str:
    """List all contacts for an account. Returns contacts as JSON."""
    import json
    result = api.sync_get_contacts_by_account(account_id)
    return json.dumps(result)


@tool
def list_all_contacts(limit: int = 100) -> str:
    """List all contacts in the system. Returns contacts as JSON array."""
    import json
    result = api.sync_get_contacts(limit=limit)
    return json.dumps(result)


@tool
def search_contacts(query: str) -> str:
    """Search contacts by name or email. Returns matching contacts as JSON."""
    import json
    all_contacts = api.sync_get_contacts(limit=100)
    q = query.lower()
    filtered = [
        c for c in all_contacts
        if q in (c.get("first_name", "") + " " + c.get("last_name", "")).lower()
        or q in c.get("name", "").lower()
        or q in c.get("email", "").lower()
        or q in c.get("job_title", "").lower()
    ]
    return json.dumps(filtered)
    """Search contacts by name or email. Returns matching contacts as JSON."""
    import json
    result = api.sync_get_contacts(search=query)
    return json.dumps(result)


TOOLS = [
    search_accounts,
    get_account,
    list_accounts,
    list_opportunities,
    get_opportunity,
    get_activities,
    get_dashboard_stats,
    list_contacts,
    list_all_contacts,
    search_contacts,
]