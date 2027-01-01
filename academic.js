(()=>{
'use strict';
const $=s=>document.querySelector(s),all=s=>[...document.querySelectorAll(s)];
const nav=$('#navigation'),toggle=$('.toggle');
function menu(on){nav.classList.toggle('open',on);toggle.setAttribute('aria-expanded',String(on))}
toggle.onclick=()=>menu(!nav.classList.contains('open'));
document.addEventListener('click',ev=>{if(!toggle.contains(ev.target))menu(false)});
document.addEventListener('keydown',ev=>{if(ev.key==='Escape'&&nav.classList.contains('open')){menu(false);toggle.focus()}});
if(!$('#pub'))return;
const scenes=all('.scene'),pause=$('#pause');let at=0,timer=0;
function load(n){const s=scenes[n];if(s.dataset.src){s.src=innerWidth<801&&s.dataset.small||s.dataset.src;delete s.dataset.src}return s}
function turn(){const n=(at+1)%scenes.length,s=load(n);if(!s.complete||!s.naturalWidth)return;scenes[at].classList.remove('on');s.classList.add('on');at=n;load((n+1)%scenes.length)}
function play(on){clearTimeout(timer);if(on){load((at+1)%scenes.length);const next=()=>{timer=setTimeout(()=>{turn();next()},scenes[at].classList.contains('figure')?10000:6000)};next()}pause.classList.toggle('stopped',!on);pause.setAttribute('aria-label',on?'Pause slideshow':'Play slideshow')}
pause.hidden=false;pause.onclick=()=>{play(pause.classList.contains('stopped'))};
if(matchMedia('(prefers-reduced-motion:reduce)').matches)play(false);else window.addEventListener('load',()=>play(true));
// Keep the running lines just under the menu bar, whatever its height.
const bar=$('.bar'),lines=$('.lines'),edge=()=>parseFloat(getComputedStyle(document.documentElement).scrollPaddingTop)||78;
if(lines&&'ResizeObserver' in window){const fit=()=>{const s=document.documentElement.style;s.setProperty('--bar',bar.offsetHeight-1+'px');s.setProperty('--lines',lines.offsetHeight+'px')},o=new ResizeObserver(fit);o.observe(bar);o.observe(lines)}
const navLinks=all('nav a');
function active(){
 let top=0,here=null;
 navLinks.forEach(a=>{let y=$(a.hash).getBoundingClientRect().top;if(y<=edge()+40&&(!here||y>top)){top=y;here=a}});
 navLinks.forEach(a=>a.classList.toggle('active',a===here))
}
window.addEventListener('scroll',active,{passive:true});active();
const cards=all('.photo'),dialog=$('.photos'),pic=$('.viewer img'),cap=$('#photoTitle'),jump=$('.viewer .more');
let current=0;
function view(n){
 current=(n+cards.length)%cards.length;
 const c=cards[current],im=c.querySelector('img');
 pic.src=im.src;pic.alt=im.alt;cap.textContent=c.querySelector('.photoTitle').textContent;
 $('.viewerBottom p').textContent=c.dataset.desc;jump.href=c.dataset.url;jump.textContent=c.dataset.link+' ↗';
 if(!dialog.open)dialog.showModal();
 dialog.scrollTop=0;
}
cards.forEach((c,i)=>c.onclick=()=>view(i));
all('[data-cmd]').forEach(b=>b.onclick=()=>{
 if(b.dataset.cmd==='close'){dialog.close();return}
 const dir=b.dataset.cmd==='next'?1:-1;
 view(current+dir);
});
dialog.onclick=e=>{if(e.target===dialog)dialog.close()};
dialog.onkeydown=e=>{if(e.key==='ArrowRight')view(current+1);if(e.key==='ArrowLeft')view(current-1)};
const chart=$('.map>svg');
if(chart){
 const tip=$('.tip'),spots=all('.dots circle'),views=$('.views');let hot=null;
 const hide=()=>{tip.hidden=true;if(hot)hot.classList.remove('hot');hot=null};
 function size(){const k=chart.viewBox.baseVal.width/chart.clientWidth,s=chart.clientWidth<600?.72:1;spots.forEach(c=>c.setAttribute('r',c.dataset.r*k*s))}
 function near(e){
  let best=null,gap=22;
  spots.forEach(c=>{const b=c.getBoundingClientRect(),d=Math.hypot(e.clientX-b.x-b.width/2,e.clientY-b.y-b.height/2);if(d<gap){gap=d;best=c}});
  if(best===hot)return;hide();if(!best)return;
  hot=best;best.classList.add('hot');tip.replaceChildren();
  const h=document.createElement('b');h.textContent=best.dataset.place;tip.append(h);
  best.dataset.who.split('|').forEach(w=>{const s=document.createElement('span');s.textContent=w;tip.append(s)});
  tip.hidden=false;
  const f=chart.parentNode.getBoundingClientRect(),b=best.getBoundingClientRect();
  const x=b.x-f.x+b.width/2,y=b.y-f.y,w=tip.offsetWidth,t=tip.offsetHeight;
  tip.style.left=Math.max(6,Math.min(f.width-w-6,x-w/2))+'px';tip.style.top=(y-t-8>0?y-t-8:y+b.height+8)+'px';
 }
 chart.addEventListener('pointermove',near);chart.addEventListener('pointerdown',near);
 chart.addEventListener('pointerleave',e=>{if(e.pointerType==='mouse')hide()});
 views.hidden=false;
 views.onclick=e=>{const b=e.target.closest('button');if(!b)return;hide();chart.setAttribute('viewBox',b.dataset.view);views.querySelectorAll('button').forEach(o=>o.setAttribute('aria-pressed',String(o===b)));size()};
 addEventListener('resize',()=>{hide();size()});size();
}
// Forms, saved in MailerLite. The white paper form also triggers the email that carries the paper.
const ml=id=>'https://assets.mailerlite.com/jsonp/2895354/forms/'+id+'/subscribe',subForm=$('#subForm'),wpForm=$('#wpForm');
async function post(url,form,skip){
 const d=new FormData(form);if(skip)d.delete(skip);d.append('ml-submit','1');d.append('anticsrf','true');
 const r=await fetch(url,{method:'POST',body:d}),j=await r.json();
 if(!r.ok||!j.success)throw 0;
}
function wire(form,url,done,also){
 if(!form)return;form.action=url;
 form.onsubmit=async e=>{
  e.preventDefault();const b=form.querySelector('button'),m=form.querySelector('.subMsg');b.disabled=true;m.textContent='Sending…';
  try{await post(url,form);if(also)await also();const to=form.elements['fields[email]'].value;form.reset();m.textContent=done.replace('{to}',to)}
  catch{m.textContent='That did not go through. Please try again, or write to Dr. Al-Bayati using the Contact section.'}
  b.disabled=false;
 };
}
const updates=ml('208308456735638611');
wire(subForm,updates,'Thank you. You are now on the list for research updates.');
wire(wpForm,ml('208395836939306727'),'Thank you. Check your email at {to}. If it asks you to confirm your address, do that first and the white paper will follow. If nothing arrives in a few minutes, look in your spam folder.',async()=>{if($('#wpNews').checked)await post(updates,wpForm,'fields[white_paper]').catch(()=>{})});
const papers=all('#pub li'),search=$('#q'),topic=$('#topic'),date=$('#date'),free=$('#free'),reset=$('#reset'),show=$('#showpapers'),count=$('#count');
let expanded=false;
const norm=t=>t.normalize('NFKD').toLowerCase().replace(/[^a-z0-9]+/g,' ').trim();
const idx=papers.map(el=>norm([el.querySelector('.titlelink').textContent,el.querySelector('p').textContent,el.dataset.doi,el.dataset.topic,el.dataset.year,topic.querySelector('[value="'+el.dataset.topic+'"]').textContent].join(' ')));
function filter(){
 const terms=norm(search.value).split(' ');let n=0;
 const filtering=!!(search.value.trim()||date.value||topic.value||free.checked);
 papers.forEach((p,i)=>{
 const match=(!topic.value||p.dataset.topic===topic.value)&&(!date.value||date.value===p.dataset.year)&&(!free.checked||'free' in p.dataset)&&terms.every(t=>idx[i].includes(t));
 if(match)n++;
 const fold=match&&!filtering&&!expanded&&n>6;
 p.classList.toggle('folded',fold);p.hidden=!match||fold;
 });
 count.textContent=n?('Showing '+(filtering||expanded?n:Math.min(6,n))+' of '+papers.length+' selected papers'):'No papers match these filters.';
 reset.hidden=!filtering;show.hidden=filtering||n<=6;
 show.textContent=expanded?'Show fewer papers':'Show all '+n+' papers';show.setAttribute('aria-expanded',String(expanded));
}
$('.filters').hidden=false;
search.oninput=filter;topic.onchange=date.onchange=free.onchange=filter;
reset.onclick=()=>{search.value=date.value=topic.value='';free.checked=false;expanded=false;filter();search.focus()};
show.onclick=()=>{expanded=!expanded;filter();if(!expanded)$('#publications').scrollIntoView()};
filter();
const projects=all('#pr li'),btn=$('#showprojects');let opened=false;
function showProjects(){
 projects.forEach((li,i)=>{li.hidden=!opened&&i>=4;li.classList.toggle('folded',li.hidden)});
 btn.setAttribute('aria-expanded',String(opened));btn.textContent=opened?'Show fewer projects':'View all '+projects.length+' projects'
}
btn.hidden=false;btn.onclick=()=>{opened=!opened;showProjects();if(!opened)$('#projects').scrollIntoView()};showProjects();
function ticker(bar,items,what){
 const box=bar.querySelector('.tickBox'),btn=bar.querySelector('.tickPause'),track=document.createElement('div'),strip=document.createElement('div');
 if(!items.length)return;
 track.className='tickTrack';strip.className='tickStrip';strip.append(...items);track.append(strip);box.append(track);
 const set=on=>{track.classList.toggle('stopped',!on);btn.classList.toggle('stopped',!on);btn.setAttribute('aria-label',(on?'Pause ':'Play ')+what)};
 if(matchMedia('(prefers-reduced-motion:reduce)').matches){box.classList.add('still');return}
 const fit=()=>{while(track.children.length>1)track.lastChild.remove();const w=strip.offsetWidth;if(!w)return;
  for(let i=Math.ceil(box.offsetWidth/w);i>0;i--){const c=strip.cloneNode(true);c.setAttribute('aria-hidden','true');c.querySelectorAll('a,button').forEach(a=>a.tabIndex=-1);track.append(c)}
  track.style.setProperty('--shift',-w+'px');track.style.setProperty('--time',w/55+'s')};
 fit();document.fonts?.ready.then(fit);let wide=innerWidth;addEventListener('resize',()=>{if(innerWidth!==wide){wide=innerWidth;fit()}});
 strip.addEventListener('focusin',e=>{if(e.target.matches(':focus-visible'))track.classList.add('held')});strip.addEventListener('focusout',()=>{track.classList.remove('held');box.scrollLeft=0});
 btn.hidden=false;btn.onclick=()=>set(track.classList.contains('stopped'));
}
ticker($('.ticker'),all('#news li').slice(0,8).map(li=>{const a=li.querySelector('a'),n=document.createElement('a'),s=document.createElement('span');n.href=a.getAttribute('href');s.textContent=a.textContent.trim();n.append(li.querySelector('time').cloneNode(true),s);return n}),'news');
const wpBar=$('.papers'),wpBox=$('#wpDialog');
if(wpBar&&wpBox&&wpBox.showModal){
 const pick=wpForm.elements['fields[white_paper]'];
 wpBar.hidden=false;
 ticker(wpBar,[...pick.options].slice(1).map(o=>{const b=document.createElement('button');b.type='button';b.dataset.paper=o.value;b.textContent=o.textContent;return b}),'white papers');
 const ask=v=>{pick.value=v;wpForm.querySelector('.subMsg').textContent='';wpBox.showModal();wpBox.scrollTop=0;wpForm.elements[v?'fields[name]':'fields[white_paper]'].focus()};
 wpBar.addEventListener('click',e=>{const b=e.target.closest('[data-paper]');if(b)ask(b.dataset.paper)});
 $('#wpAll').onclick=()=>ask('');$('.wpClose').onclick=()=>wpBox.close();
 wpBox.addEventListener('mousedown',e=>{if(e.target===wpBox){const r=wpBox.getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)wpBox.close()}});
}
const stories=all('#news li'),more=$('#shownews');let allNews=false;
function showNews(){stories.forEach((li,i)=>li.hidden=!allNews&&i>=3);more.hidden=stories.length<=3;more.setAttribute('aria-expanded',String(allNews));more.textContent=allNews?'Show less news':'View all '+stories.length+' news items'}
more.onclick=()=>{allNews=!allNews;showNews()};showNews();
if(location.hash==='#committees')$('#committees').open=true;
// Sections breathe in each time they scroll into view. Skipped for people who ask their device for less motion.
if('IntersectionObserver' in window&&!matchMedia('(prefers-reduced-motion: reduce)').matches){
 const parts=all('main section h2, main section h2~p, main section li, main section details, main section figure, .photo.note, .funding img, #subForm, #subscribe p, .book')
  .filter(e=>!e.closest('.hero,.ticker,details li')&&!e.parentElement.closest('li,figure,#subForm,dialog'));
 const enter=new IntersectionObserver(list=>{
  let n=0;
  list.forEach(({target:e,isIntersecting:on})=>{if(on&&!e.classList.contains('seen')){e.style.setProperty('--wait',Math.min(n++,6)*.12+'s');e.classList.add('seen')}});
 },{rootMargin:'0px 0px -12% 0px'});
 const leave=new IntersectionObserver(list=>list.forEach(({target:e,isIntersecting:on})=>{if(!on&&!e.contains(document.activeElement))e.classList.remove('seen')}));
 parts.forEach(e=>{e.classList.add('reveal');enter.observe(e);leave.observe(e)});
}
})();
