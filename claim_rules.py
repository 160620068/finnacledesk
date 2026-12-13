"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

import re
from datetime import date


def _normalize_vendor(vendor: str) -> str:
    """Normalize vendor name: lowercase, collapse spaces to one, trim edges."""
    return re.sub(r'\s+', ' ', vendor.strip()).lower()


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    # Step 3: Build duplicate detection set
    duplicate_set = {
        (_normalize_vendor(earlier["vendor"]), earlier["expense_date"])
        for earlier in earlier_claims
    }

    # Step 4: Initialize checks list
    checks = []

    # Step 5: FIN-001 meal limit check
    grade = claim.get("grade", "")
    amount = float(claim["amount"])
    limit = rules["meal_limit"].get(grade)
    
    if limit is None:
        fin001_passed = False
        checked_msg = f"No limit known for grade '{grade}'"
    else:
        fin001_passed = amount <= limit
        checked_msg = f"₹{amount:,.2f} against limit ₹{limit:,.2f} for grade {grade}"
    
    checks.append({
        "rule_id": "FIN-001",
        "name": "Meal limit for grade",
        "checked": checked_msg,
        "passed": fin001_passed
    })

    # Step 6: FIN-003 deadline check
    expense_date = date.fromisoformat(claim["expense_date"])
    age_days = (today - expense_date).days
    max_age = rules["max_age_days"]
    fin003_passed = age_days <= max_age
    
    checks.append({
        "rule_id": "FIN-003",
        "name": "Submitted within deadline",
        "checked": f"{age_days} days old against limit of {max_age} days",
        "passed": fin003_passed
    })

    # Step 7: FIN-008 duplicate check
    normalized_vendor = _normalize_vendor(claim["vendor"])
    claim_key = (normalized_vendor, claim["expense_date"])
    fin008_passed = claim_key not in duplicate_set
    
    if fin008_passed:
        checked_msg = "No earlier claim with same vendor and date"
    else:
        checked_msg = f"Duplicate of earlier claim: {claim['vendor']} on {claim['expense_date']}"
    
    checks.append({
        "rule_id": "FIN-008",
        "name": "No duplicate claim",
        "checked": checked_msg,
        "passed": fin008_passed
    })

    # Step 8: Determine the decision
    if not fin008_passed:
        decision, decided_by = "refused", "FIN-008"
    elif not fin003_passed:
        decision, decided_by = "refused", "FIN-003"
    elif not fin001_passed:
        decision, decided_by = "manager_review", ""
    else:
        decision, decided_by = "approved", "AUTO-001"

    # Step 9: Return the result
    return {
        "decision": decision,
        "decided_by": decided_by,
        "checks": checks
    }
