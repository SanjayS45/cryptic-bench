"""Reconstruct the dated research set from public answer pages."""
import datetime as dt,html,re,subprocess,json,time,pathlib
def build():
 rows=[]
 for i in range(28):
  d=dt.date(2026,11,25)+dt.timedelta(days=i)
  url=f'https://crypticle.org/minute-cryptic-answer-{d:%B}-{d.day}-{d.year}/'.lower()
  src=subprocess.check_output(['curl','-fsSL','--max-time','30','--retry','2',url],text=True)
  def find(regex):return html.unescape(re.search(regex,src)[1]).strip()
  row=dict(id=str(d),source=url,clue=find(r'<h2 class="clue-text">(.*?)<span'),enum=find(r'class="enumeration">\((.*?)\)'),answer=find(r'class="answer-word">(.*?)</p>'))
  print(row,flush=True);rows.append(row);time.sleep(.55)
 return rows
if __name__=='__main__':
 pathlib.Path('archive.json').write_text(json.dumps(build(),ensure_ascii=False,indent=2)+'\n')
