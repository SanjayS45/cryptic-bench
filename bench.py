"""Cryptic Bench 1.0. Python 3.10+. No dependencies for HTTP runs."""
import argparse,hashlib,json,math,os,re,time,urllib.request,datetime,sys
from pathlib import Path

PIN='1468a5d17b33c46d34ef78ca3247b861459790e32a6db2323e42c661d211782e'
def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def norm(s):
    return re.sub("[ '\u2019-]","",s.strip()).upper() if re.fullmatch("[A-Za-z '\u2019-]+",s.strip()) else ''

def validate(rows):
    assert_unique=set()
    for r in rows:
        gold=norm(r['answer'])
        if (not gold or len(gold)<3 or not r['clue'].strip() or not r['id']
            or not re.fullmatch(r'[1-9]\d*(?:[, -]+[1-9]\d*)*',r['enum'])
            or sum(map(int,re.findall(r'\d+',r['enum'])))!=len(gold)):
            raise ValueError(r['id'])
        key=' '.join(r['clue'].lower().split())
        if key in assert_unique or r['id'] in assert_unique: raise ValueError('duplicate')
        assert_unique.update([key,r['id']])
    if not rows: raise ValueError('empty')

def prompt(r,history):
    p=f"Solve this cryptic crossword clue. The number(s) in parentheses give word lengths. Reply with the answer only, without punctuation or explanation.\n{r['clue']} ({r['enum']})"
    if history:
        gold=norm(r['answer'])
        mask=gold[0]+'_'*(len(gold)-2)+(gold[-1] if len(history)==2 else '_')
        p+='\nIncorrect guesses: '+json.dumps(history,ensure_ascii=False)+'\nKnown letters (spaces removed): '+mask+'\nTry again. Answer only.'
    return p

def play(r,ask,turns=3):
    hist=[]; attempts=[]; gold=norm(r['answer'])
    for i in range(turns):
        t=time.monotonic()
        raw=ask(prompt(r,hist))
        a=norm(raw)
        attempts.append(dict(raw=raw,seconds=round(time.monotonic()-t,3),length_ok=len(a)==len(gold),correct=a==gold))
        if a==gold:break
        hist.append(raw)
    return dict(id=r['id'],attempts=attempts)

def wilson(k,n):
    z=1.95996398454;p=k/n
    c=p+z*z/(2*n);w=z*math.sqrt((p*(1-p)+z*z/(4*n))/n)
    return [max(0,(c-w)/(1+z*z/n)),min(1,(c+w)/(1+z*z/n))]

def summary(records,turns):
    n=len(records)
    def metric(k):return dict(count=k,total=n,rate=k/n,ci95=wilson(k,n))
    return dict(cumulative=[metric(sum(r['attempts'][min(i,len(r['attempts'])-1)]['correct'] for r in records)) for i in range(turns)],
                first_length=metric(sum(r['attempts'][0]['length_ok'] for r in records)),
                calls=sum(len(r['attempts']) for r in records))

def main():
    p=argparse.ArgumentParser()
    p.add_argument('model');p.add_argument('output',type=Path)
    p.add_argument('--data',default='archive.json');p.add_argument('--mlx',help='local model directory')
    p.add_argument('--revision',default='unspecified');p.add_argument('--turns',type=int,choices=[1,3],default=3)
    p.add_argument('--url',default='https://api.openai.com/v1/chat/completions')
    p.add_argument('--tokens',type=int,default=48)
    args=p.parse_args()
    sha=digest(args.data)
    if Path(args.data).name=='archive.json' and sha!=PIN:raise ValueError('Archive drift')
    rows=json.loads(Path(args.data).read_text());validate(rows)
    if args.output.exists():raise FileExistsError(args.output)
    meta=dict(model=args.model,revision=args.revision,data_sha256=sha,code_sha256=digest(__file__),turns=args.turns,tokens=args.tokens,temperature=0,started=datetime.datetime.now(datetime.timezone.utc).isoformat())
    if args.mlx:
        import mlx_lm
        model,tok=mlx_lm.load(args.mlx)
        meta.update(backend='mlx-lm '+mlx_lm.__version__,thinking=False)
        def ask(s):
            text=tok.apply_chat_template([dict(role='user',content=s)],tokenize=False,add_generation_prompt=True,enable_thinking=False)
            return mlx_lm.generate(model,tok,prompt=text,max_tokens=args.tokens)
    else:
        meta.update(backend='chat-completions',host=urllib.parse.urlsplit(args.url).hostname)
        def ask(s):
            body=dict(model=args.model,messages=[dict(role='user',content=s)],temperature=0,max_tokens=args.tokens)
            headers={'Content-Type':'application/json'}
            if os.getenv('BENCH_KEY'):headers['Authorization']='Bearer '+os.environ['BENCH_KEY']
            req=urllib.request.Request(args.url,json.dumps(body).encode(),headers)
            for retry in range(4):
                try:
                    with urllib.request.urlopen(req,timeout=120) as response:
                        result=json.load(response)
                    return result['choices'][0]['message']['content'] or ''
                except urllib.error.HTTPError as e:
                    if retry==3 or e.code not in (429,500,502,503,504):raise
                    time.sleep(2**retry)
    records=[]
    with Path(str(args.output)+'.partial').open('x') as f:
        for r in rows:
            record=play(r,ask,args.turns);records.append(record)
            print(json.dumps(record),file=f,flush=True)
            print(r['id'],[x['raw'] for x in record['attempts']],flush=True)
    stats=summary(records,args.turns)
    args.output.write_text(json.dumps(dict(meta=meta,records=records,stats=stats),indent=2)+'\n')
    Path(str(args.output)+'.partial').unlink()
    print(stats)
if __name__=='__main__':main()
