"""Synthetic diagnostic: graph expansion on designed fixtures; not a model or city score."""
import json
from sanad_one.urban import Index, Record

def evaluate():
    rows=[]
    for field, question, linked in [('transit','route closure','interchange'),('energy','renovation cost','insulation savings'),('green','construction permit','tree register')]:
        docs=[Record('a',field,'row 1',question),Record('b',field,'row 2',linked),Record('c',field,'row 3',question+' archive')]
        index=Index(docs,[('a','b')]); relevant={'a','b'}
        row={'field':field}
        for name,expand in [('bm25',False),('graph',True)]:
            hits={r.id for r in index.search(question,{field},k=2,expand=expand)}
            row[name]={'precision@2':len(hits&relevant)/2,'recall@2':len(hits&relevant)/len(relevant)}
        rows.append(row)
    return {'scope':'three constructed linked-evidence fixtures; designed diagnostic, not held-out generalization','rows':rows,'live_falcon':'NOT MEASURED','uae_embedding':'NOT MEASURED'}
if __name__=='__main__': print(json.dumps(evaluate(),indent=2))
