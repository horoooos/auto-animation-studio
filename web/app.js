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
const slotLabels={ready:'Сценарий принят для сборки',empty:'Нет идеи',no_script:'Нет полного сценария',
  no_source:'Нет разбора источника',awaiting_editor:'Черновик ждёт независимой проверки',unreviewed:'Нет редакционной проверки',archive_only:'Рендер разрешён только точному архиву',format:'Не тот формат',
  storyboard:'Раскадровка не совпадает с репликами',length:'Длина текста вне допуска',invalid:'Неверные данные слота'};
let data;
function plan(){
  const selected=data.days.find(d=>d.day===$('day').value);
  const rows=selected?.items||[];
  const slots=selected?.renderSlots||[],ready=slots.filter(s=>s.state==='ready');
  $('count').textContent=slots.length?ready.length+' из '+slots.length:'Нет проверки';
  $('planLabel').textContent='СЦЕНАРИИ ДЛЯ СБОРКИ'+(selected?' · '+date(selected.day+'T08:00:00Z',false):'');
  const list=$('slotStatus');list.replaceChildren();
  if(!slots.length)list.append(el('p','Для этой даты нет проверки входных данных рендера.'));
  for(const s of [...slots].sort((a,b)=>a.time.localeCompare(b.time))){
    list.append(el('li',s.time+' МСК · '+s.format+' · '+(slotLabels[s.state]||'Нет проверки')));
  }
  $('ideas').replaceChildren();
  if(!rows.length)$('ideas').append(el('p','Пока нет выпусков с подтверждённым источником. Видео без разбора сюда не попадают.'));
  for(const item of [...rows].sort((a,b)=>a.time.localeCompare(b.time))){
    const card=el('details',''),top=el('summary',''),slot=el('div',''),name=el('div',''),beats=el('ol','');
    slot.append(el('time',item.time),el('span',item.format));
    name.append(el('b',item.title),el('time',item.location+' · '+(slotLabels[slots.find(s=>s.id===item.id)?.state]||'Без проверки')));
    top.append(slot,name);
    item.beats.forEach(b=>beats.append(el('li',b)));
    card.append(top,el('span',item.series||item.topic),beats);
    if(item.related){
      const other=rows.find(r=>r.id===item.related);
      const full=data.posts.find(p=>p.title===other?.title);
      if(other)card.append(full?link('Полная история · '+other.title,'https://youtu.be/'+encodeURIComponent(full.video)):el('p','Полная история · '+other.title+' · '+other.time+' МСК'));
    }
    if(item.shots)card.append(el('p','Раскадровка · '+item.shots.length+' реплик · '+new Set(item.shots).size+' типов сцен'));
    const post=data.posts.find(p=>p.title===item.title);
    if(post)card.append(link('Найдено в ленте YouTube','https://www.youtube.com/watch?v='+encodeURIComponent(post.video)));
    if(item.source?.analysis){
      const src=item.source;
      card.append(el('h3',src.mode==='narrative-v1'?'Источник исходного правила':'Оригинал на YouTube'),link(src.name+' · '+src.original,'https://www.youtube.com/watch?v='+encodeURIComponent(src.video)),el('p',src.basis),el('p',src.analysis),el('h3','Версия Макса'),beats);
    }
    if(item.cover){
      const pic=el('img','');pic.src=item.cover;pic.alt=item.title;pic.loading='lazy';pic.style='width:100%;max-height:350px;object-fit:contain;margin:12px auto';
      card.append(pic,link('Открыть превью',item.cover),el('p',item.method+' · '+item.topic));
      if(item.variants){
        const choices=el('div','','variants');
        item.variants.forEach((v,n)=>{
          const btn=el('button','Вариант '+['А','Б','В'][n]);
          btn.onclick=()=>{pic.src=v;openCover.href=v};
          choices.append(btn);
        });
        const openCover=link('Скачать выбранный вариант',item.cover);
        card.append(choices,openCover);
      }
      if(item.source&&!item.source.analysis)card.append(link('Тема из ленты '+item.source.name,'https://www.youtube.com/watch?v='+encodeURIComponent(item.source.video)));
      const desc=el('p',item.description);desc.style.whiteSpace='pre-line';
      const copyDesc=el('button','Скопировать описание');copyDesc.onclick=async()=>{try{await navigator.clipboard.writeText(item.description);copyDesc.textContent='Скопировано'}catch{copyDesc.textContent='Выдели описание выше'}};
      card.append(el('h3','Описание'),desc,copyDesc,el('h3','Теги · '+item.tags.length+' шт. · '+item.tagCost+'/500'),el('p',item.tags.join(', ')));
      const copy=el('button','Скопировать теги');copy.onclick=async()=>{try{await navigator.clipboard.writeText(item.tags.join(','));copy.textContent='Скопировано'}catch{copy.textContent='Выдели теги выше'}};
      card.append(copy);

    }
    if(item.script){
      const lines=el('details','');
      lines.append(el('summary','Сценарий · '+item.script.length+' реплик'));
      item.script.forEach(s=>lines.append(el('p',s.startsWith('>')?'Второй голос — '+s.slice(1):s)));
      card.append(lines);
    }
    $('ideas').append(card);
  }
  const sources=data.days.find(d=>d.day===$('day').value)?.sources||[];
  const leaders=$('leaders');leaders.replaceChildren();
  const clips=sources.flatMap(s=>s.trends||[]).sort((a,b)=>b.speed-a.speed);
  if(clips.length){
    leaders.append(el('h3','Сигналы по открытым просмотрам в час'));
    for(const v of clips.slice(0,10)){
      const block=el('div','','post');
      block.append(el('small',v.name+' · '+v.views.toLocaleString('ru')+' просм. · '+Math.round(v.speed).toLocaleString('ru')+' в час'),
        el('br',''),link(v.original,(v.category==='short'?'https://www.youtube.com/shorts/':'https://youtu.be/')+encodeURIComponent(v.video)),
        el('p',v.lane==='hook'?'Только для приёмов монтажа, не для сюжета':v.evidence?'Есть материал автора для разбора':v.verified?'Архивная редакционная проверка':'Только сигнал, нужен материал автора'));
      leaders.append(block);
    }
    leaders.append(el('h3','Источники с материалом для сценариев'));
  }
  for(const s of sources)for(const v of s.leaders||[]){
    const block=el('div','','post');
    block.append(el('small',s.name+' · '+(v.lift==null?'Мало данных':'×'+v.lift)+' · '+v.views+' просмотров'),el('br',''),link(v.original,'https://youtu.be/'+encodeURIComponent(v.video)));
    leaders.append(block);
  }
  if(!leaders.children.length)leaders.append(el('p','Для выбранной даты нет сравнительных замеров.'));
  const lanes={theme:'сюжеты',reserve:'резерв сюжетов',hook:'приёмы монтажа'};
  $('sources').textContent=sources.map(s=>s.name+' · '+(lanes[s.lane]?lanes[s.lane]+' · ':'')+(s.feedOK===false?'лента недоступна':s.seen)+(s.eligible!=null?' (с материалом для разбора '+s.eligible+')':'')).join('   /   ')||(rows.some(r=>r.source?.analysis)?'Отобрано вручную · '+rows.length+' видео':'Архив');
}
async function status(){
 const res=await fetch('status.json',{cache:'no-store'});
 if(!res.ok)throw Error();
 const d=await res.json();
 window.studioHQ?.showPlan(d);
 if(data?.updated===d.updated)return;
 const keep=$('day').value;data=d;
 $('update').textContent='План обновлён '+date(d.updated)+' МСК';
 const stale=Date.now()-Date.parse(d.updated)>13*3600000;
 $('flags').replaceChildren(el('span',stale?'План устарел':'План собран',stale?'warn':''),el('span',d.feedOK&&d.posts.length?'Есть видео в ленте':'Публикации не подтверждены','warn'));
 $('day').replaceChildren();
 for(const entry of [...d.days].reverse()){
   const opt=el('option',date(entry.day+'T08:00:00Z',false)+(entry.day===d.today?' • сегодня':entry.day>d.today?(Date.parse(entry.day)-Date.parse(d.today)>86400000?' • через два дня':' • завтра'):''));
   opt.value=entry.day;$('day').append(opt);
 }
 $('day').value=d.days.some(x=>x.day===keep)?keep:(d.days.find(x=>x.day>d.today)||[...d.days].reverse().find(x=>x.items.length)||d.days.at(-1)).day;
 plan();
 growth(d);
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
 $('ciTime').replaceChildren(test?link(date(test.updated_at)+' · тест движка','https://github.com/'+repo+'/actions/runs/'+test.id):'Нет сведений о тесте');
}
async function refresh(){
 $('refresh').disabled=true;
 await Promise.all([status().catch(()=>{$('update').textContent='Нет свежих данных. Повтори обновление.';window.studioHQ?.planUnavailable()}),logs().catch(()=>{$('ci').textContent='Нет связи';$('runs').textContent='Журнал недоступен. Открой GitHub по ссылке «Все».'}),window.studioHQ?.refresh()]);
 $('refresh').disabled=false;
}
$('day').onchange=plan;$('refresh').onclick=refresh;refresh();
setInterval(()=>{if(!document.hidden)refresh()},120000);

const cloud='https://auto-animation-studio.onrender.com';
async function renderStatus(slot){
 const box=$('renderJobs');
 try{
  box.textContent='Подключение к Render…';
  if(Number.isInteger(slot))await fetch(cloud+'/build/'+slot,{method:'POST'});
  const res=await fetch(cloud+'/',{cache:'no-store'});
  if(!res.ok)throw Error();
  const {day,jobs,errors={},renderScope}=await res.json();
  const today=data?.days.find(x=>x.day===day);
  box.replaceChildren(el('p',day+' · день выпуска по Москве'));
  if(renderScope==='immutable_archive_only')box.append(el('p','Сборка доступна только проверенным архивным входным данным. Готовый файл не означает допуск к публикации.'));
  if(!today){box.append(el('p','Нет плана на текущую дату'));return;}
  if(!today.items.length)box.append(el('p','В плане на этот день пока нет идей для сборки.'));
  for(const row of today.items){
    const i=Number(row.id.split('-').at(-1));
    const id=day+'-'+i, state=jobs[id], target=cloud+'/'+id+'/';
    box.append(el('p',row.title));
    const published=data.posts.find(p=>p.title===row.title);
    if(published)box.append(link('Опубликовано','https://youtu.be/'+encodeURIComponent(published.video)));
    if(state==='ready'){
      box.append(link('Смотреть MP4',target+'episode.mp4'),el('br',''),link('Обложка',target+'cover.png'),el('br',''),link('Субтитры',target+'captions.srt'));
    }else if(state){
      if(errors[id])box.append(el('span',errors[id],'bad'));
      box.append(el('span',({queued:'В очереди',voice:'Озвучка',movie:'Анимация',failed:'Ошибка сборки'})[state]||state));
    }else if(published){continue;}else if(today.renderSlots?.some(s=>s.id===row.id&&s.state==='ready')){
      const b=el('button','Собрать '+(row.format+' · '+row.time));
      b.disabled=Object.values(jobs).some(x=>['movie','voice','queued'].includes(x));
      b.onclick=()=>renderStatus(i);box.append(b);
    }else box.append(el('span',slotLabels[today.renderSlots?.find(s=>s.id===row.id)?.state]||'Нет проверки сценария'));
  }
  if(Object.values(jobs).some(x=>['movie','voice','queued'].includes(x))) {
    clearTimeout(renderStatus.timer); renderStatus.timer=setTimeout(()=>renderStatus(),18000);
  }
 }catch{box.textContent='Сервер пока не ответил. Повторите проверку через минуту.';}
}
$('cloudStatus').onclick=()=>renderStatus();

function growth(d){
 const items=d.days.flatMap(x=>x.items);
 const known=p=>items.find(row=>row.title===p.title);
 const ranked=d.posts.filter(p=>Number.isFinite(p.views)).sort((a,b)=>b.views-a.views);
 const area=$('ranking');
 area.replaceChildren();
 if(!ranked.length)area.append(el('p','В ленте пока нет счётчиков просмотров.'));
 for(const p of ranked.slice(0,7)){
   const row=el('div','','rank');
   const bar=el('progress','');bar.max=ranked[0].views||1;bar.value=p.views;
   row.append(link(p.title,'https://youtu.be/'+encodeURIComponent(p.video)),el('b',p.views.toLocaleString('ru-RU')),bar);
   area.append(row);
 }
 const experiments=$('experiments');experiments.replaceChildren();
 for(const [kind,label] of [['compact','Короткий монтаж'],['standard','Обычный монтаж']]){
   const group=(d.samples||[]).filter(p=>(known(p)?.experiment||'standard')===kind&&known(p)?.format==='Shorts');
   const hours=p=>p.hours;
   const done=group.filter(p=>hours(p)>=24);
   experiments.append(el('p',label+' · '+group.length+' замеров · '+(done.length<3?'ждём три ролика старше суток':Math.round(done.reduce((sum,p)=>sum+p.views/hours(p),0)/done.length)+' просмотров в час в среднем')));
 }
 const history=$('history');history.replaceChildren();
 for(const row of items.filter(r=>r.weight!=null).reverse().slice(0,14))history.append(el('p',row.id.slice(0,10)+' · '+row.topic+' · приоритет ×'+row.weight));
 if(!history.children.length)history.append(el('p','Приоритет тем ещё не пересчитывался.'));
}
