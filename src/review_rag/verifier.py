from __future__ import annotations


def filter_grounded_bugs(bugs: list[dict], evidence: list[dict]) -> tuple[list[dict], list[str]]:
    valid_citations = {
        str(item.get("citation", "")).split(":")[0]
        for item in evidence
        if item.get("citation")
    }
    grounded: list[dict] = []
    dropped: list[str] = []
    for bug in bugs:
        cit = str(bug.get("citation", ""))
        path_part = cit.split(":")[0]
        if path_part and path_part in valid_citations:
            grounded.append(bug)
        else:
            dropped.append(f"Abstained ungrounded bug claim: {bug.get('title', 'untitled')}")
    return grounded, dropped
