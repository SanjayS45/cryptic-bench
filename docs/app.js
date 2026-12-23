const $=id=>document.getElementById(id);
const examples=[['Quiet when listen is scrambled (6)','LISTEN','SILENT','“Scrambled” signals a rearrangement.'],['Angered, disturbed and furious (7)','ANGERED','ENRAGED','“Disturbed” changes the order.'],['Players scramble to find herb (7)','PLAYERS','PARSLEY','“Scramble” moves the letters.']];

let ex=0;
function draw(){
 const [clue,a,b,info]=examples[ex],w=64*a.length,used=new Set();
 $('example').textContent=clue;$('explain').textContent=info;
 let lines='',tiles='';
 function tile(x,y,c,i,fill){
 return '<g class="tile" style="animation-delay:'+i+'s"><rect x="'+(x-27)+'" y="'+y+'" width="54" height="54" rx="5" fill="'+fill+'"/><text x="'+x+'" y="'+(y+38)+'" text-anchor="middle" fill="#191b2b" font-family="Georgia" font-size="32">'+c+'</text></g>'}
 Array.from(a).forEach((c,i)=>{
 let j=Array.from(b).findIndex((v,k)=>v===c&&!used.has(k));used.add(j);
 const x=i*64+32,y=j*64+32,color=['#e0ff92','#ff946a','#c1b4ff','#ffe885','#76dacd','#ffaddc','#9ee4ff'][i];
 lines+='<path class="wire" style="animation-delay:'+i*.06+'s" fill="none" stroke="'+color+'" stroke-width="3" d="M'+x+' 60 C'+x+' 127 '+y+' 91 '+y+' 161"/>';
 tiles+=tile(x,6,c,i*.05,'#fff8e6')+tile(y,160,c,.92+i*.08,color);
 });
 $('weave').innerHTML='<svg role="img" aria-label="'+a+' rearranges to '+b+'" viewBox="0 0 '+w+' 220">'+lines+tiles+'</svg>';
}
$('next').onclick=()=>{ex=(ex+1)%examples.length;draw()};$('replay').onclick=draw;draw();
let assisted=false,solver=0,day=20;
const names=['4B + Lexicon','Lexicon','Qwen3 4B','Qwen3 1.7B','Qwen3 0.6B'],types=['Hybrid agent','Dictionary rules','Instruct 2507','Direct model','Direct model'];
function add(parent,tag,content,cls){
 const el=document.createElement(tag);if(content!==undefined)el.textContent=content;if(cls)el.className=cls;parent.append(el);return el;
}
function show(){
 $('first').setAttribute('aria-pressed',!assisted);$('last').setAttribute('aria-pressed',assisted);
 $('caption').textContent=(assisted?'Solved within three guesses, with up to two revealed letters.':'One guess per clue, with no letters revealed.')+' Select a square to inspect the guesses.';
 $('scores').replaceChildren();
 DATA.runs.forEach((run,i)=>{
 const row=add($('scores'),'div',undefined,'row'),name=add(row,'div');
 add(name,'strong',names[i]);add(name,'small',types[i]);
 const grid=add(row,'div',undefined,'tiles');
 run.records.forEach(({id,attempts},j)=>{
 const a=attempts.at(assisted?-1:0),btn=add(grid,'button','',a.correct?'hit':a.length_ok?'near':'miss');
 btn.title=names[i]+' · '+id+' · '+(a.correct?'Solved':a.length_ok?'Wrong answer':'Other miss');
 btn.setAttribute('aria-label',btn.title);
 if(solver===i&&day===j)btn.classList.add('selected');
 btn.onclick=()=>{solver=i;day=j;document.querySelector('.selected')?.classList.remove('selected');btn.classList.add('selected');detail();$('detail').scrollIntoView({block:'nearest'})};
 });
 const m=run.stats.cumulative.at(assisted?-1:0),val=add(row,'div');
 add(val,'strong',m.count+' / '+m.total);add(val,'small',(m.rate*100).toFixed(1)+'%');
 });detail()
}
function detail(){
 const item=DATA.items[day],record=DATA.runs[solver].records[day],gold=item.answer.replace(/[^A-Z]/gi,'');
 $('which').textContent=names[solver]+'   /   CLUE '+(day+1)+' OF 28';
 $('date').textContent=new Date(item.id+'T12:00:00').toLocaleDateString('en-US',{month:'long',day:'numeric'})+' ('+item.enum+')';
 $('guesses').replaceChildren();
 record.attempts.forEach((a,i)=>{
 const card=add($('guesses'),'article');
 const mask=i===0?'NO HINT':gold[0]+'_'.repeat(gold.length-2)+(i===2?gold.at(-1):'_');
 add(card,'div','0'+(i+1)+'   /   '+mask,'label');
 add(card,'pre',a.raw||'No guess');
 add(card,'small',a.correct?'✓ Exact match':a.length_ok?'Right length, wrong answer':a.raw?'Wrong length or format':'No candidate');
 if(record.options?.[i]?.length){const d=add(card,'details');add(d,'summary','Dictionary options');add(d,'small',record.options[i].join(', '))}
 });
 $('gold').textContent='Answer · '+item.answer+'  /  Full attempt history';
 $('source').href=item.source;
}
$('first').onclick=()=>{assisted=false;show()};$('last').onclick=()=>{assisted=true;show()};
$('prevDay').onclick=()=>{day=(day+27)%28;show()};$('nextDay').onclick=()=>{day=(day+1)%28;show()};show();
