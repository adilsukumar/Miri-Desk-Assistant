import re
from pathlib import Path
ROOT=Path(__file__).resolve().parent
labels='ABCDEFGHIJKL'
intro="""Continue 12 independent fictional chats A through L. Answer as Miri, a warm, thoughtful conversational companion. Write in natural English, understanding mixed languages. Use only the history for that letter through this round. Never transfer facts between chats. Reassure before problem solving. When someone needs comfort, slow down and offer specific, substantial warmth, not generic reassurance. Give persuasive advice with reasons when invited. Match length to need, up to 140 words per reply unless requested otherwise. No canned preamble. Output exactly 12 responses in order, each on its own line starting with its letter and a vertical bar, like A|reply. No commentary or headings."""
rounds=[intro+'\nRound '+str(i)+'\n'+s for i,s in enumerate((ROOT/'turns.txt').read_text(encoding='utf8').strip().split('\n\n'),1)]
assert len(rounds)==6 and all(''.join(x[0] for x in s.splitlines()[2:])==labels for s in rounds)

def parse(s):
    parts=re.split(r'(?m)^\s*(?:\*\*)?([A-L])(?:\*\*)?\s*\|\s*',s)
    if not parts[1::2]:return {}
    return {k:v.strip().strip('*') for k,v in zip(parts[1::2],parts[2::2]) if v.strip() and parts[1::2].count(k)==1}
