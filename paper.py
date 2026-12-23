from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
path='docs/paper.pdf'
c=canvas.Canvas(path,pagesize=(612,792));c.setTitle("Cryptic Bench | Solving Minute Cryptic with small language models")
ink='#1b1c30';purple='#5940bd';gray='#555568';light='#eeebfa'
def box(x,y,w,h,color):
 c.setFillColor(HexColor(color));c.rect(x,792-y-h,w,h,fill=1,stroke=0)
def t(x,y,s,size=11,font='Helvetica',color=ink):
 c.setFillColor(HexColor(color));c.setFont(font,size);c.drawString(x,792-y,s)
def para(y,s,x=48,w=516,size=11.4,leading=15.7):
 p=Paragraph(s,ParagraphStyle('a',fontName='Helvetica',fontSize=size,leading=leading,textColor=HexColor(ink)))
 h=p.wrap(w,900)[1];p.drawOn(c,x,792-y-h);return y+h
def head(i,topic,title):
 box(0,0,612,792,'#fffef9');t(48,42,'CRYPTIC BENCH    /    RESEARCH PILOT',10,'Courier-Bold',purple);t(414,42,'23 DEC 2026   /   V1.0',10,'Courier-Bold',purple)
 box(48,55,516,1,ink);t(48,88,topic,10,'Courier-Bold',purple);t(48,129,title,32,'Times-Bold')
 box(48,745,516,1,ink);t(48,764,'INDEPENDENT STUDY     /     MINUTE CRYPTIC',9,'Courier-Bold',gray);t(515,764,f'0{i} / 04',9,'Courier-Bold',purple)
def sub(y,s):t(48,y,s,19,'Times-Bold')
def end(y):print(y);assert y<740;c.showPage()
head(1,'01    /    ABSTRACT & FINDINGS','Can small models solve Minute Cryptic?')
y=para(151,'Three 4-bit Qwen3 models each scored <b>0 out of 28</b> on a single unaided guess. Giving the 4B model a dictionary shortlist raised that score to 2. With two letter reveals available, the hybrid reached 6, exactly the same six puzzles as the dictionary rules alone. The clearest benefit of the model in this sample was getting to those answers sooner.')
box(48,235,516,199,light)
t(64,259,'CUMULATIVE SOLVES    /    28 PUZZLES',10,'Courier-Bold',purple)
for j,s in enumerate(['No hint','First letter','Both ends']):t(276+j*94,285,s,10,'Helvetica-Bold')
for i,(label,vals) in enumerate([('Qwen3 4B + lexicon',[2,6,6]),('Lexicon alone',[2,3,6]),('Qwen3 4B Instruct',[0,1,1]),('Qwen3 1.7B',[0,0,0]),('Qwen3 0.6B',[0,0,0])]):
 y=311+i*25;t(64,y,label,11,'Helvetica-Bold')
 for j,v in enumerate(vals):
  x=277+j*94;box(x,y-9,58,9,'#dad4f0');box(x,y-9,58*v/6,9,purple);t(x+64,y,str(v),10,'Helvetica-Bold')
sub(473,'What counts as solving?')
y=para(486,'A cryptic clue typically offers a definition and a second route through wordplay. The solver sees the clue and the number of letters in each answer word. Our test asks whether it can submit the exact grid entry. Correct guesses count even without a valid explanation. A correct word embedded in extra commentary can fail.')
sub(y+34,'Why isolate the daily clue?')
y=para(y+48,'Cryptonite [3] established a large benchmark for ambiguous cryptic clues. Sadallah and colleagues [4] studied the difficulties language models face on this task. We focus on a single daily game [1], where no crossing entries are supplied. Controlled reveals let us separate a first answer from recovery after feedback. Different sources, prompts and budgets preclude a direct score comparison with those studies.')
y=para(y+19,'<b>Scope.</b> This is a small, public, retrospective pilot. It tests compact local models under a short answer budget. It cannot rank frontier models or establish human performance.',size=10.7)
end(y)
head(2,'02    /    METHODS','One clue, up to three submissions')
sub(166,'Sample and provenance')
y=para(179,'We used all 28 dates from 25 November through 22 December 2026, inclusive, from the public Crypticle archive [2]. This yields four instances of each weekday. Each record stores the date, URL, clue, enumeration and answer. All clue texts and answers are distinct. Four answers span multiple words. We verified length consistency and pinned the file by SHA-256. The transcription is a secondary source without independent double annotation.')
sub(y+30,'Inputs and feedback')
y=para(y+43,'Each request starts fresh. The first message uses this template, with the clue and enumeration inserted on a second line. The model sees no date, source or answer key.')
box(48,y+11,516,67,light)
for i,s in enumerate(['Solve this cryptic crossword clue. The number(s) in parentheses give word','lengths. Reply with the answer only, without punctuation or explanation.','{clue} ({enumeration})']):t(60,y+30+i*16,s,10.4,'Courier')
y=para(y+91,'A miss triggers another request with prior outputs and the first letter in a blank pattern. A second miss reveals the last letter too. Solvers stop on success or after three attempts. The assisted score combines feedback, extra computation and retries. It cannot isolate the effect of letters alone. These rules are specific to this experiment.')
sub(y+29,'Models and tools')
y=para(y+42,'We ran MLX-LM 0.32.2 on Apple M3 with the MLX Community 4-bit Qwen3 0.6B, 1.7B and 4B Instruct 2507 snapshots. Each used its chat template, thinking disabled, greedy decoding and up to 48 new tokens per guess. We ran each setting once, without external search. Snapshot revisions and dictionary checksums accompany the traces.')
y=para(y+12,'The rule solver indexes macOS web2 and web2a by sorted letters. It prioritizes anagrams of whole adjacent words, then searches contiguous letters forward and backward, initials and final letters. It takes the first unseen candidate consistent with the mask or abstains. The hybrid offers the same filtered list to the 4B model, removes submitted candidates and falls back to the direct prompt if none remain. The model can ignore the list.')
end(y)
head(3,'03    /    RESULTS','Where the guesses went wrong')
y=para(150,'The primary endpoint is exact first-submission accuracy. The secondary endpoint is success by guess three. Each date has equal weight. We trim outer whitespace, ignore case, spaces, hyphens and straight or curly apostrophes, then compare ASCII letters. Blank, malformed and truncated submissions remain in the denominator.')
for i,row in enumerate([['System','First, % (95% CI)','Assisted, % (95% CI)','Length¹','Calls'],['4B + lexicon','7.1 (2.0–22.6)','21.4 (10.2–39.5)','20','76'],['Lexicon','7.1 (2.0–22.6)','21.4 (10.2–39.5)','21','79'],['4B Instruct','0 (0–12.1)','3.6 (0.6–17.7)','7','83'],['1.7B','0 (0–12.1)','0 (0–12.1)','3','84'],['0.6B','0 (0–12.1)','0 (0–12.1)','0','84']]):
 y=229+i*25
 if i%2==0:box(48,y,516,25,light)
 for x,s in zip([56,167,304,455,521],row):t(x,y+17,s,10.2,'Helvetica-Bold' if i==0 else 'Helvetica')
y=para(388,'¹ First guesses with an accepted format and the correct total letter count, regardless of spelling. Calls include rule-solver turns. The 406 recorded attempts cover all 140 solver–clue pairs.',size=10,leading=13)
sub(y+30,'Formatting accounts for many failures')
y=para(y+44,'The smallest model returned digits alone on 12 dates and never submitted a valid letter string. The 1.7B model repeated an identical raw output on consecutive turns for 20 clues. Eight first responses from the 4B model spanned multiple lines. Its only assisted success was SAW on 14 December, after guessing Wet. A longer budget or constrained decoding could change these outcomes.')
sub(y+29,'Paired evidence is limited')
y=para(y+43,'The hybrid and rule solver traded one first-guess win each. With hints, the hybrid beat the direct 4B model on five dates and lost on none. Under equal win probabilities on those five discordant dates, the two-sided exact McNemar p-value is 0.0625. This exploratory contrast has no multiplicity adjustment. It provides weak evidence for a general advantage.')
y=para(y+12,'Wilson 95% intervals treat dates as independent draws. Shared setters and weekly patterns may violate that assumption. The intervals describe hypothetical sampling uncertainty, not variation over random seeds. Even zero successes leaves an upper bound near 12%.',size=10.6,leading=14)
end(y)
head(4,'04    /    INTERPRETATION & REPLICATION','What did the model add?')
sub(163,'A closer look at 15 December')
y=para(177,'The six letters in SECURE can also spell RESCUE. The dictionary returned five candidates including both CEREUS and RESCUE. Rules took CEREUS, then RECUSE after the first reveal, then RESCUE once the last letter was known. The hybrid selected RESCUE immediately. On 12 December the pattern reversed. Rules found AMPERSAND first, while the hybrid chose RAGEOUSLY before correcting itself.')
y=para(y+12,'The hybrid had a nonempty initial shortlist on 21 dates. Of the six puzzles both systems ultimately solved, the hybrid needed ten submissions in total and the rules needed thirteen. The other 22 puzzles exhausted both budgets. Fewer submissions may still cost more in time or compute because dictionary lookup is inexpensive.')
sub(y+30,'Limits and a stronger next evaluation')
y=para(y+43,'All clues were publicly searchable. We cannot exclude memorization. The sample was visible during tool design and the hybrid was added after early results. Treat it as development evidence. A stronger study would freeze prompts, tools and budgets first, then register a future date window and capture predictions before solutions circulate. Keep sources and scoring keys outside the agent environment.')
y=para(y+12,'For a future leaderboard, use a separate development set and at least 385 independent test dates for roughly ±5 percentage points at 95% confidence near 50% accuracy. Increase that target for clustering. Include multiple model families, a retry-only control, matched compute budgets, repeated seeds for sampling, and blinded human review of wordplay. Report missing calls and costs alongside paired results.')
sub(y+29,'Sources and replication materials')
y+=39
for i,(s,url) in enumerate([('Minute Cryptic. Original daily puzzle.','https://www.minutecryptic.com/'),('Crypticle. Minute Cryptic answer archive, accessed 23 December 2026.','https://crypticle.org/minute-cryptic/archive/'),('Cryptonite: A Cryptic Crossword Benchmark for Extreme Ambiguity in Language (2021).','https://arxiv.org/abs/2103.01242'),('Sadallah et al. What Makes Cryptic Crosswords Challenging for LLMs? (2024).','https://arxiv.org/abs/2412.09012')]):
 y+=17;t(48,y,f'[{i+1}]  '+s,10,'Helvetica',purple);c.linkURL(url,(48,792-y-3,560,792-y+11))
y=para(y+13,'The companion code package includes a reconstruction script, recorded attempts, model identifiers, scoring tests and a paired analysis script. See README.md for commands.',size=10,leading=13)
end(y);c.save()
