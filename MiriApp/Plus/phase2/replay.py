"""Replay captured provider results through current output checks without network calls."""
from trial import json, root, sys, cases
from unittest.mock import patch

sys.path.insert(0,str(root.parent))
import adil, cloud

for route,model in [('or',cloud.MODELS[1]),('kilo',cloud.KILO_SUPER)]:
    count=0
    for i,chat in enumerate(cases,1):
        history=[]
        for j,t in enumerate(chat,1):
            f=root/'runs'/('final-'+route)/f'{i}-{j}.json'
            if not f.exists():continue
            saved=json.loads(f.read_text(encoding='utf8'))
            assert saved['text']==t
            d=dict(text=t,context=True,extraHistory=True,continuity=True,history=history)
            with patch.object(cloud,'reply',return_value=dict(saved)),patch.object(adil.route_health,'finish'):
                result=adil.call(d,'',model,lambda event:None)
            if 'problem' in result:
                print(route,f.stem,result['problem'])
                continue
            count+=1
            output=result['spoken']+' '+result['details']
            if result!=saved:
                print(route,f.stem,'edited',len(output.split()),'words')
            history.extend([dict(role='user',content=t),dict(role='assistant',content=output)])
    print(route,count,'accepted')
