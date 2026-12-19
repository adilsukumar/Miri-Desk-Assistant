"""Only consume the explicit, bounded conversation. Never load a vault or a device tool."""
import json

SYSTEM="You are Miri. Give an accurate, warm, concise answer. Ask if essential information is missing. Never claim to have taken a device action."

def dialog(text,history):
    if not isinstance(history,str) or len(history)>16000:raise ValueError("History is too long")
    rows=json.loads(history or '[]')
    if not isinstance(rows,list) or len(rows)>8 or len(rows)%2:
        raise ValueError("Expected up to four complete prior turns")
    rows.append(dict(role="user",content=text))
    for i,row in enumerate(rows):
        if (not isinstance(row,dict) or set(row)!={'role','content'}
            or row['role']!=('assistant' if i%2 else 'user')):
            raise ValueError("Conversation roles must alternate")
        s=row["content"]
        if not isinstance(s,str) or not s.strip() or len(s)>2000 or '<|' in s:
            raise ValueError("Use a short plain-text message")
    return [dict(role='system',content=SYSTEM),*rows]
