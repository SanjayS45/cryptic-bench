"""Alternative HTTP adapter for reasoning endpoints with max_completion_tokens."""
from bench import *
def main():
    p=argparse.ArgumentParser()
    p.add_argument('model');p.add_argument('output',type=Path)
    p.add_argument('--data',default='archive.json')
    p.add_argument('--url',default='https://api.openai.com/v1/chat/completions')
    p.add_argument('--budget',type=int,default=4096)
    args=p.parse_args()
    if args.output.exists():raise FileExistsError(args.output)
    sha=digest(args.data)
    if Path(args.data).name=='archive.json' and sha!=PIN:raise ValueError('drift')
    rows=json.loads(Path(args.data).read_text());validate(rows)
    meta=dict(model=args.model,backend='chat-completions-budget',turns=3,tokens=args.budget,
              data_sha256=sha,code_sha256=digest(__file__),core_sha256=digest('bench.py'),
              host=urllib.parse.urlsplit(args.url).hostname,started=datetime.datetime.now(datetime.timezone.utc).isoformat())
    records=[]
    def ask(prompt_text):
        body=dict(model=args.model,max_completion_tokens=args.budget,messages=[dict(role='user',content=prompt_text)])
        request=urllib.request.Request(args.url,json.dumps(body).encode(),{'Content-Type':'application/json','Authorization':'Bearer '+os.environ['BENCH_KEY']})
        with urllib.request.urlopen(request,timeout=240) as response:
            result=json.load(response)
        usage.append(dict(model=result.get('model'),usage=result.get('usage'),finish=result['choices'][0].get('finish_reason')))
        return result['choices'][0]['message']['content'] or ''
    with Path(str(args.output)+'.partial').open('x') as f:
        for r in rows:
            usage=[]
            z=play(r,ask);z['responses']=usage;records.append(z)
            print(json.dumps(z),file=f,flush=True)
    args.output.write_text(json.dumps(dict(meta=meta,records=records,stats=summary(records,3)),indent=2)+'\n')
    Path(str(args.output)+'.partial').unlink()
if __name__=='__main__':main()
