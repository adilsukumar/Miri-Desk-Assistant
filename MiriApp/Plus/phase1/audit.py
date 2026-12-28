"""Manual audit of requested results. Do not apply these ratings to a new run."""
from review import answers,blind
checks='E1 E2 E3 E4 E5 E6 I2 I3 I4 I5 D3 D6 H6 G6 L3 L6'.split()
supervl='or-nemotron-3.5-super-vl'
nano='or-nemotron-3-nano-omni-30b-a3b-reasoning'
flash='or-nemotron-3.5-lightning'
passed={
    'chatgpt':'E1 E2 E3 E4 E6 I2 I3 D3 D6 H6 G6 L3 L6',
    supervl:'E1 E2 E3 E4 E5 E6 I2 D3 D6 G6 L3 L6',
    'nvidia':'E1 E4 I2 D3 G6 L3 L6',
    nano:'E1 E2 I2',
    flash:'E1 E2 I2 I3',
    'freeai':'E1 E2 E3 I2 I3 D3 L3',
}
if __name__=='__main__':
    for n,s in passed.items():
        correct=set(s.split())
        present=set(answers[n]) & set(checks)
        assert correct<=present
        print(n,len(correct),len(present),''.join('+' if t in correct else '-' if t in present else '.' for t in checks))
    for t,pick in zip('A2 B3 G2 C2 F1 F3'.split(),[6,2,2,6,1,5]):
        print(t,blind(t)[pick-1])
