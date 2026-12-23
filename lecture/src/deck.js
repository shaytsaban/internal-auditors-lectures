(function(){
'use strict';
var Q=new URLSearchParams(location.search),B=document.body,stage=document.querySelector('.stage'),deck=document.querySelector('.deck');
var root=document.documentElement,slides=[].slice.call(document.querySelectorAll('.slide')),live=document.getElementById('live');
var calm=matchMedia('(prefers-reduced-motion: reduce)').matches||Q.has('still');
B.classList.add('js');if(calm)root.classList.add('calm');
var $=function(s,e){return [].slice.call((e||document).querySelectorAll(s));};
var steps=slides.map(function(s){var m=+(s.dataset.steps||0);$('[data-s],[data-h]',s).forEach(function(e){m=Math.max(m,+(e.dataset.s||0),+(e.dataset.h||0));});return m;});
var st=slides.map(function(){return 0;}),cur=-1,reading=false,NOTES=window.NOTES||null,pw=null,t0=null;

slides.forEach(function(s,i){
  s.setAttribute('role','group');s.setAttribute('aria-roledescription','שקופית');
  s.setAttribute('aria-label',(i+1)+' מתוך '+slides.length+': '+s.dataset.title);
});

function fit(){
  var full=!!document.fullscreenElement||Q.has('shot');
  var H=innerHeight-(full?0:56),z=Math.min(innerWidth/1920,H/1080);root.style.setProperty('--sc',z);root.style.setProperty('--tp',Math.max(0,(H-1080*z)/2)+'px');
  root.classList.toggle('fs',full);
  var p=document.querySelector('.pic');if(reading&&p)root.style.setProperty('--rs',p.clientWidth/1920);
}
addEventListener('resize',fit);document.addEventListener('fullscreenchange',fit);

function countUp(el){
  var to=+el.dataset.count,suf=el.dataset.suf||'',f=function(v){return Math.round(v).toLocaleString('en-US')+suf;};
  cancelAnimationFrame(el._r);if(calm||reading){el.textContent=f(to);return;}
  var a=performance.now();(function t(n){var p=Math.min(1,Math.max(0,(n-a)/900));el.textContent=f(to*(1-Math.pow(1-p,3)));if(p<1)el._r=requestAnimationFrame(t);})(a);
}
/* slide specific drawing */
var DOT=[[0,0,0],[0,0,0],[11,0,0],[64,0,0],[85,80,0],[85,80,38]];
var HOOK={
  dots:function(k,s){var v=DOT[k],d=$('.dfield i',s);d.forEach(function(e,i){e.className=i<v[2]?'r':i<v[0]?'u':i>=220-v[1]?'n':'';});
    s.querySelector('.kn').style.visibility=k>=4?'':'hidden';s.querySelector('.kr').style.visibility=k>=5?'':'hidden';
    s.querySelector('.ku').style.visibility=k>=2?'':'hidden';},
  eighteen:function(k,s){var g=+s.querySelector('input').value;$('.g100 i',s).forEach(function(e,i){e.className=k>=1&&i<18?'f':i<g?'g':'';});}
};
function paint(i,k,quiet){
  var s=slides[i],fresh=[];s.dataset.step=k;
  $('[data-s]',s).forEach(function(e){var on=+e.dataset.s<=k;if(on&&!e.classList.contains('on')){fresh.push(e);if(!quiet)$('[data-count]',e).forEach(countUp);}e.classList.toggle('on',on);});
  $('[data-h]',s).forEach(function(e){e.classList.toggle('lit',+e.dataset.h<=k);});
  $('[data-on]',s).forEach(function(e){var on=e.dataset.on.split(',').indexOf(String(k))>=0;if(on&&!e.classList.contains('lit'))fresh.push(e);e.classList.toggle('lit',on);});
  if(HOOK[s.id])HOOK[s.id](k,s);
  return fresh;
}
function say(t){live.textContent='';setTimeout(function(){live.textContent=t;},60);}
function ui(){
  document.querySelector('.prog i').style.width=((cur+1)/slides.length*100)+'%';
  document.querySelector('.cnt').textContent=(cur+1)+' מתוך '+slides.length;
  document.title=(cur+1)+'. '+slides[cur].dataset.title;
  try{history.replaceState(null,'','#'+(cur+1)+(st[cur]?'.'+st[cur]:''));}catch(e){}
  notes();
}
function go(i,k){
  i=Math.max(0,Math.min(slides.length-1,i));
  if(cur>=0&&cur!==i){var old=slides[cur];$('.was').forEach(function(e){e.classList.remove('was');});old.classList.remove('cur');if(!calm){old.classList.add('was');setTimeout(function(){old.classList.remove('was');},420);}}
  slides[i].classList.remove('was');cur=i;st[i]=Math.max(0,Math.min(steps[i],k||0));
  $('[data-s]',slides[i]).forEach(function(e){e.classList.remove('on');});void slides[i].offsetWidth;
  slides[i].classList.add('cur');paint(i,st[i]);ui();
  say('שקופית '+(i+1)+' מתוך '+slides.length+': '+slides[i].dataset.title);
}
function plain(e){var c=e.cloneNode(true);c.querySelectorAll('[aria-hidden=true],[data-s]:not(.on)').forEach(function(x){x.remove();});c.querySelectorAll('br,p,h3,li,td,th,div,b,span').forEach(function(x){x.after(' ');});return c.textContent.trim().replace(/\s+/g,' ').replace(/ ([.,?!:])/g,'$1');}
function step(k){st[cur]=k;var f=paint(cur,k);ui();var t=slides[cur].dataset['say'+k]||f.map(plain).filter(Boolean).join('. ').replace(/([.?!:]״?)\. /g,'$1 ');if(t)say(t.slice(0,400));}
function next(){if(t0===null&&cur===0)t0=Date.now();if(st[cur]<steps[cur])step(st[cur]+1);else if(cur<slides.length-1)go(cur+1,0);}
function prev(){if(st[cur]>0)step(st[cur]-1);else if(cur>0)go(cur-1,steps[cur-1]);}

function mode(r){
  reading=r;B.classList.toggle('reading',r);stage.classList.toggle('read',r);stage.classList.toggle('play',!r);
  $('.canvas').forEach(function(c){c.inert=r;c.setAttribute('aria-hidden',r?'true':'false');if(!r)c.removeAttribute('aria-hidden');});
  slides.forEach(function(s,i){if(r)paint(i,steps[i],true);s.setAttribute('role',r?'region':'group');});
  fit();
  if(!r)go(cur<0?0:cur,0);else{document.title=B.dataset.title;try{history.replaceState(null,'','?read');}catch(e){}if(cur>0)slides[cur].scrollIntoView();}
}
function full(){if(document.fullscreenElement)document.exitFullscreen();else if(root.requestFullscreen)root.requestFullscreen();}
function dlg(id){var d=document.getElementById(id);if(d.open)d.close();else d.showModal();}

/* presenter window, only in the private build that carries NOTES */
function notes(){
  if(!NOTES||!pw||pw.closed)return;
  var n=NOTES[slides[cur].id]||{},d=pw.document,el=t0===null?0:Math.floor((Date.now()-t0)/1000);
  var nx=st[cur]<steps[cur]?'עוד '+(steps[cur]-st[cur])+' שלבים בשקופית הזו':(slides[cur+1]?'השקופית הבאה: '+slides[cur+1].dataset.title:'סוף ההרצאה');
  var key=cur+'.'+st[cur];
  if(d.body.dataset.k!==key){d.body.dataset.k=key;d.getElementById('n').innerHTML='<p class="a">דקות '+n.from+' עד '+n.to+' · שקופית '+(cur+1)+' מתוך '+slides.length+'</p><h1>'+slides[cur].dataset.title+'</h1>'+n.html+'<p class="nx">'+nx+'</p>';d.scrollingElement.scrollTop=0;}
  var m=el/60,s=d.getElementById('c');s.textContent=(t0===null?'השעון יתחיל בלחיצה הראשונה':Math.floor(m)+':'+('0'+el%60).slice(-2)+(m>n.to+1?' · איחור של '+Math.round(m-n.to)+' דק׳':m<n.from-1?' · לפני הזמן':' · בזמן'));
  s.className=t0!==null&&m>n.to+1?'late':'';
}
function openNotes(){
  if(!NOTES)return;
  pw=window.open('','notes','width=900,height=900');if(!pw)return;
  pw.document.open();pw.document.write('<!doctype html><html lang="he" dir="rtl"><head><meta charset="utf-8"><title>הערות מרצה</title><style>'+document.querySelector('style').textContent.split('/*ENDFONTS*/')[0]+'body{font:24px/1.55 Plex,Arial;margin:0;padding:84px 32px 40px;color:#12141A;background:#FDFDFC}#c{position:fixed;top:0;right:0;left:0;background:#12141A;color:#fff;padding:12px 32px;font-weight:700;font-size:28px}#c.late{background:#D3182A}h1{font-size:36px;line-height:1.2;margin:4px 0 14px}.a{color:#4A5160;font-size:20px;margin:0}.nx{margin-top:26px;padding-top:14px;border-top:3px solid #FFDD2E;font-weight:700}li{margin:8px 0}h2{font-size:22px;color:#1E3FE0;margin:20px 0 4px}</style></head><body><div id="c"></div><div id="n"></div></body></html>');pw.document.close();
  pw.document.addEventListener('keydown',keys);notes();
}
setInterval(notes,1000);

function keys(e){
  if(e.metaKey||e.ctrlKey||e.altKey||document.querySelector('dialog[open]'))return;
  var c=e.code,k=e.key,t=e.target;
  if(reading){if(c==='KeyR')mode(false);return;}
  var range=t.matches&&t.matches('input'),btn=t.closest&&t.closest('button,a,.ui');
  if(range&&/^Arrow|^Home|^End/.test(k))return;
  if((k===' '||k==='Enter')&&btn)return;
  var hit=true;
  if(k==='ArrowLeft'||k==='PageDown'||k===' '||k==='Enter'||k==='ArrowDown')next();
  else if(k==='ArrowRight'||k==='PageUp'||k==='Backspace'||k==='ArrowUp')prev();
  else if(k==='Home')go(0,0);else if(k==='End')go(slides.length-1,0);
  else if(c==='KeyF')full();else if(c==='KeyT')dlg('toc');else if(c==='KeyR')mode(true);
  else if(c==='KeyB'||k==='.')stage.classList.toggle('black');
  else if(c==='KeyN'&&NOTES)openNotes();else if(k==='?'||c==='KeyH')dlg('help');
  else hit=false;
  if(hit)e.preventDefault();
}
document.addEventListener('keydown',keys);
stage.addEventListener('click',function(e){if(reading||e.target.closest('a,button,input,label'))return;next();});
var tx=null;stage.addEventListener('touchstart',function(e){tx=e.target.closest('input')?null:e.touches[0].clientX;},{passive:true});
stage.addEventListener('touchend',function(e){if(tx===null||reading)return;var d=e.changedTouches[0].clientX-tx;tx=null;if(Math.abs(d)>60){e.preventDefault();if(d>0)next();else prev();}});
$('[data-do]').forEach(function(b){b.addEventListener('click',function(){({next:next,prev:prev,full:full,toc:function(){dlg('toc');},help:function(){dlg('help');},read:function(){mode(true);scrollTo(0,0);},play:function(){mode(false);},notes:openNotes})[b.dataset.do]();});});
$('dialog .x').forEach(function(b){b.addEventListener('click',function(){b.closest('dialog').close();});});
if(!NOTES)$('.priv').forEach(function(e){e.remove();});
var ol=document.querySelector('#toc ol');slides.forEach(function(s,i){var li=document.createElement('li'),b=document.createElement('button');b.innerHTML='<b>'+(i+1)+'</b><span></span>';b.lastChild.textContent=s.dataset.title;b.addEventListener('click',function(){document.getElementById('toc').close();go(i,0);});li.appendChild(b);ol.appendChild(li);});
var gi=document.querySelector('#eighteen input');gi.addEventListener('input',function(){document.querySelector('#eighteen output').textContent=gi.value+'%';HOOK.eighteen(st[cur],slides[cur]);});
gi.addEventListener('pointerup',function(){setTimeout(function(){gi.blur();},0);});
var idle;function wake(){root.classList.remove('idle');document.querySelector('.ui').classList.remove('idle');clearTimeout(idle);idle=setTimeout(function(){root.classList.add('idle');document.querySelector('.ui').classList.add('idle');},2500);}
addEventListener('mousemove',wake);addEventListener('keydown',function(){});wake();
addEventListener('beforeprint',function(){slides.forEach(function(s,i){paint(i,steps[i],true);});});
addEventListener('afterprint',function(){if(!reading)paint(cur,st[cur],true);});

function hash(){var m=/^#(\d+)(?:\.(\d+|e))?$/.exec(location.hash);if(!m)return false;var i=+m[1]-1;if(cur===i&&String(st[i])===(m[2]||'0'))return true;go(i,m[2]==='e'?steps[Math.min(i,steps.length-1)]:+(m[2]||0));return true;}
addEventListener('hashchange',function(){if(!reading)hash();});
window.DECK={go:go,next:next,prev:prev,steps:steps,slides:slides,mode:mode};
var phone=matchMedia('(max-width:800px)').matches&&!Q.has('play');
mode(Q.has('read')||(phone&&!location.hash));
if(!reading)hash();
fit();
})();
