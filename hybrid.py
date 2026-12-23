"""Experimental dictionary-assisted MLX policy. Falls back to the ordinary prompt."""
from lexicon import *
import mlx_lm

def main(folder,revision,output,*paths):
    model,tok=mlx_lm.load(folder)
    words={norm(w) for path in paths for w in Path(path).read_text(errors='ignore').splitlines()}-{''}
    index=defaultdict(set)
    for w in words:index[''.join(sorted(w))].add(w)
    rows=json.loads(Path('archive.json').read_text());validate(rows)
    if digest('archive.json')!=PIN:raise ValueError('drift')
    records=[]
    for r in rows:
        pool=search(r['clue'],sum(map(int,re.findall(r'\d+',r['enum']))),words,index)
        shown=[]
        def ask(s):
            mask=re.search(r'Known letters \(spaces removed\): (\w+)\nTry again. Answer only.$',s)
            options=[w for w in pool if not mask or re.fullmatch(mask[1].replace('_','.'),w)]
            shown.append(options)
            if options:s+='\nChoose the most plausible answer from these dictionary candidates: '+', '.join(options)+'. Output just one candidate.'
            text=tok.apply_chat_template([dict(role='user',content=s)],tokenize=False,add_generation_prompt=True,enable_thinking=False)
            raw=mlx_lm.generate(model,tok,prompt=text,max_tokens=48)
            if norm(raw) in pool:pool.remove(norm(raw))
            return raw
        z=play(r,ask);z['options']=shown;records.append(z)
        print(r['id'],z['attempts'][-1]['correct'],flush=True)
    meta=dict(model='Qwen3 4B + lexicon',backend='mlx-lm '+mlx_lm.__version__,revision=revision,turns=3,temperature=0,tokens=48,code_sha256=digest(__file__),data_sha256=digest('archive.json'),dictionaries={Path(p).name:digest(p) for p in paths})
    Path(output).write_text(json.dumps(dict(meta=meta,records=records,stats=summary(records,3)),indent=2)+'\n')
if __name__=='__main__':main(*sys.argv[1:])
