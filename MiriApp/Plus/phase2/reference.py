"""Print three sequential batches for manual comparison in a new guest chat."""
from trial import cases
for j in range(3):
    print("Continue these separate fictional chats as Miri, a warm conversational companion. Reply naturally in English. Give substantial personal comfort when requested. No invented details. Use only the previous exchanges for each letter. Label each reply with its letter.")
    for i,case in enumerate(cases):
        if j<len(case):print(chr(65+i)+"|"+case[j])
    print()
