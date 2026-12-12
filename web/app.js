'use strict';
const $=id=>document.getElementById(id);
const repo='horoooos/auto-animation-studio';
const date=(v,time=true)=>new Date(v).toLocaleString('ru-RU',{timeZone:'Europe/Moscow',day:'numeric',month:'short',...(time?{hour:'2-digit',minute:'2-digit'}:{})});
function el(tag,body,cls=''){
  const n=document.createElement(tag); n.textContent=body;n.className=cls;return n;
}
function link(title,url){
  const n=el('a',title+' ↗');n.href=url;n.target='_blank';n.rel='noopener';return n;
}
let data;
function plan(){
  const rows=data.days.find(d=>d.day===$('day').value)?.items||[];
  $('ideas').replaceChildren();
  if(!rows.length)$('ideas').append(el('p','Запас идей исчерпан. Требуются новые темы.'));
  for(const item of rows){
    const card=el('details',''),top=el('summary',''),slot=el('div',''),name=el('div',''),beats=el('ol','');
    slot.append(el('time',item.time),el('span',item.format));
    name.append(el('b',item.title),el('time',item.location+' · Идея'));
    top.append(slot,name);
    item.beats.forEach(b=>beats.append(el('li',b)));
    card.append(top,beats);$('ideas').append(card);
  }
}
async function status(){
 const res=await fetch('status.json',{cache:'no-store'});
 if(!res.ok)throw Error();
 const d=await res.json();
 if(data?.updated===d.updated)return;
 const keep=$('day').value;data=d;
 $('update').textContent='План обновлён '+date(d.updated)+' МСК';
 const stale=Date.now()-Date.parse(d.updated)>13*3600000;
 $('flags').replaceChildren(el('span',stale?'План устарел':'План собран',stale?'warn':''),el('span','Автозагрузка выключена','warn'));
 const today=d.days.find(day=>day.day===d.today);
 $('count').textContent=today?.items.length===3?'2 Shorts + 1 выпуск':'Нет плана';
 $('day').replaceChildren();
 for(const entry of [...d.days].reverse()){
   const opt=el('option',date(entry.day+'T08:00:00Z',false)+(entry.day===d.today?' • план':''));
   opt.value=entry.day;$('day').append(opt);
 }
 $('day').value=d.days.some(x=>x.day===keep)?keep:d.today;
 plan();
 $('total').textContent=d.feedOK?d.posts.length+' видео':'Нет связи';
 $('feed').textContent=d.feedOK?'Проверено '+date(d.updated):'Лента недоступна';
 $('videos').replaceChildren();
 if(!d.posts.length)$('videos').append(el('p',d.feedOK?'В открытой ленте канала пока нет видео.':'YouTube не ответил. Проверь канал по ссылке выше.'));
 for(const p of d.posts){
   const row=el('div','','post');
   row.append(link(p.title,'https://www.youtube.com/watch?v='+encodeURIComponent(p.video)),el('time',date(p.date)+' МСК · YouTube'));
   $('videos').append(row);
 }
}
async function logs(){
 const res=await fetch('https://api.github.com/repos/'+repo+'/actions/runs?per_page=10');
 if(!res.ok)throw Error();
 const rows=(await res.json()).workflow_runs.filter(r=>r.head_branch==='main');
 const state=r=>r.status!=='completed'?'В работе':({success:'Успешно',cancelled:'Отменён',skipped:'Пропущен'}[r.conclusion]||'Ошибка');
 $('runs').replaceChildren();
 for(const r of rows.slice(0,6)){
   const row=el('div','','run');
   row.append(el('span',state(r),r.status!=='completed'?'warn':r.conclusion==='success'?'':'bad'),link((r.name==='Test studio'?'Тест видео':'Сборка сайта')+' #'+r.run_number,'https://github.com/'+repo+'/actions/runs/'+r.id),el('time',date(r.created_at)+' МСК'));
   $('runs').append(row);
 }
 let test=rows.find(r=>r.name==='Test studio');
 if(!test){
   const last=await fetch('https://api.github.com/repos/'+repo+'/actions/workflows/test.yml/runs?branch=main&per_page=1');
   if(last.ok)test=(await last.json()).workflow_runs[0];
 }
 $('ci').textContent=test?state(test):'Нет данных';
 $('ciTime').replaceChildren(test?link(date(test.updated_at)+' · пилот №1','https://github.com/'+repo+'/actions/runs/'+test.id):'Нет сведений о тесте');
}
async function refresh(){
 $('refresh').disabled=true;
 await Promise.all([status().catch(()=>{$('update').textContent='Нет свежих данных. Повтори обновление.'}),logs().catch(()=>{$('ci').textContent='Нет связи';$('runs').textContent='Журнал недоступен. Открой GitHub по ссылке «Все».'})]);
 $('refresh').disabled=false;
}
$('day').onchange=plan;$('refresh').onclick=refresh;refresh();
setInterval(()=>{if(!document.hidden)refresh()},120000);
