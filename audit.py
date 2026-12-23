"""Re-score raw responses and publish an aligned, clue-free browser data file."""
from bench import *
from itertools import combinations

def paired(a,b):
    wins=sum(x and not y for x,y in zip(a,b))
    losses=sum(y and not x for x,y in zip(a,b))
    n=wins+losses
    return dict(wins=wins,losses=losses,delta=(wins-losses)/len(a),
                exact_p=min(1,2*sum(math.comb(n,i) for i in range(min(wins,losses)+1))/2**n))

def audit(rows,run,sha):
    turns=run['meta']['turns']
    if sha!=run['meta']['data_sha256'] or len(rows)!=len(run['records']):raise ValueError('mismatched dataset')
    for r,record in zip(rows,run['records']):
        guesses=iter(a['raw'] for a in record['attempts'])
        regenerated=play(r,lambda _:next(guesses,""),turns)
        def clean(x):return [(a['raw'],a['correct'],a['length_ok']) for a in x['attempts']]
        if r['id']!=record['id'] or clean(regenerated)!=clean(record):raise ValueError('corrupt record')
    if summary(run['records'],turns)!=run['stats']:raise ValueError('corrupt stats')

def main(data,output,*paths):
    rows=json.loads(Path(data).read_text());validate(rows)
    runs=[json.loads(Path(p).read_text()) for p in paths]
    for run in runs:
        audit(rows,run,digest(data))
        print(run['meta']['model'],run['stats'])
    if len(set(r['meta']['turns'] for r in runs))!=1:raise ValueError('different budgets')
    for a,b in combinations(runs,2):
        def hits(run,i):return [x['attempts'][i]['correct'] for x in run['records']]
        print(a['meta']['model'],b['meta']['model'],[paired(hits(a,i),hits(b,i)) for i in [0,-1]])
    payload=dict(items=[{k:r[k] for k in ['id','enum','source','answer']} for r in rows],runs=runs)
    Path(output).write_text('const DATA='+json.dumps(payload)+';\n')
if __name__=='__main__':main(*sys.argv[1:])
