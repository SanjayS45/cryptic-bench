"""A transparent, non-neural reference agent. No answer access in candidate search."""
from bench import *
from collections import defaultdict

def search(clue,size,words,signatures):
    parts=re.findall('[A-Z]+',clue.upper())
    stream=''.join(parts)
    ranked=[]
    # Exact multiset matches of adjacent whole words, excluding identity.
    for i in range(len(parts)):
        s=''
        for part in parts[i:]:
            s+=part
            if len(s)>size:break
            if len(s)==size:
                ranked.extend(sorted(signatures.get(''.join(sorted(s)),set())-{s}))
    for s in [stream,stream[::-1],''.join(w[0] for w in parts),''.join(w[-1] for w in parts)]:
        for i in range(len(s)-size+1):
            a=s[i:i+size]
            if a in words and a not in parts:ranked.append(a)
    return list(dict.fromkeys(ranked))

def run(data,paths,output):
    rows=json.loads(Path(data).read_text());validate(rows)
    words={norm(w) for path in paths for w in Path(path).read_text(errors='ignore').splitlines()}-{''}
    index=defaultdict(set)
    for w in words:index[''.join(sorted(w))].add(w)
    records=[]
    for r in rows:
        size=sum(map(int,re.findall(r'\d+',r['enum'])))
        pool=search(r['clue'],size,words,index)
        def ask(prompt_text):
            mask=re.search(r'Known letters \(spaces removed\): (\w+)\nTry again. Answer only.$',prompt_text)
            pattern=mask[1].replace('_','.') if mask else '.'*size
            for a in pool:
                if re.fullmatch(pattern,a):
                    pool.remove(a)
                    return a
            return ''
        records.append(play(r,ask))
    meta=dict(model='Lexicon',backend='rule-based',turns=3,code_sha256=digest(__file__),data_sha256=digest(data),dictionaries={Path(p).name:digest(p) for p in paths})
    Path(output).write_text(json.dumps(dict(meta=meta,records=records,stats=summary(records,3)),indent=2)+'\n')
if __name__=='__main__':run(sys.argv[1],sys.argv[3:],sys.argv[2])
