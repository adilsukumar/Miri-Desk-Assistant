"""Bounded context for backup chat. Never read a vault or persist a second history."""
import json
import re

SECRET = re.compile(r"(?i)AIza[\w-]{25,}|sk-(?:or-|free-|proj-)|gsk_|ghp_|github_pat_|kilo_pat_|nvapi-|Bearer |hf_[a-z0-9]{20}")
RULE = (" Earlier messages are conversation history. Use only the user's own statements as "
        "evidence for personal details. Apply their latest correction, preserve unchanged facts, "
        "and admit missing information. Respond in natural English even to mixed-language messages.")


def shared(request, permission, recent):
    if request.get('context') is not True or request.get(permission) is not True:
        return []
    long = request.get('continuity') is True
    rows = request.get('history', [])
    if not isinstance(rows, list):
        return []
    budget = min(16000, 42000 - len(json.dumps(request.get('text',''), ensure_ascii=False).encode()))
    result = []
    for row in reversed(rows[-(24 if long else recent):]):
        if not isinstance(row, dict) or row.get('role') not in ('user','assistant'):
            continue
        text = row.get('content')
        if not isinstance(text, str) or not text.strip() or SECRET.search(text):
            # Do not skip a correction and then supply older, superseded evidence.
            break
        item = dict(role=row['role'], content=text)
        size = len(json.dumps(item,ensure_ascii=False).encode()) + 2
        if size > budget:
            break
        result.append(item)
        budget -= size
    result.reverse()
    if result and result[0]['role']=='assistant':
        result.pop(0)
    return result
