(function(){
'use strict';
var Q=new URLSearchParams(location.search),B=document.body,stage=document.querySelector('.stage'),deck=document.querySelector('.deck');
var root=document.documentElement,slides=[].slice.call(document.querySelectorAll('.slide')),live=document.getElementById('live');
var calm=matchMedia('(prefers-reduced-motion: reduce)').matches||Q.has('still');
B.classList.add('js');if(calm)root.classList.add('calm');
var $=function(s,e){return [].slice.call((e||document).querySelectorAll(s));};
var STEP=['s','h','ring','strike','drop','mv','on','w','p','hl','cut','stamp','erase','lens','out'];
var steps=slides.map(function(s){var m=+(s.dataset.steps||0);$(STEP.map(function(a){return '[data-'+a+']';}).join(','),s).forEach(function(e){STEP.forEach(function(a){if(e.dataset[a]!==undefined)m=Math.max(m,+e.dataset[a].split(',').pop());});});return m;});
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

/* the marker: rings and strike lines drawn by hand, at the size of the text they mark */
function rnd(n){var x=Math.sin(n*12.9898)*43758.5453;return x-Math.floor(x);}
function smooth(p){var d='M'+p[0][0].toFixed(1)+' '+p[0][1].toFixed(1);for(var i=1;i<p.length-1;i++){var a=p[i],b=p[i+1];d+='Q'+a[0].toFixed(1)+' '+a[1].toFixed(1)+' '+((a[0]+b[0])/2).toFixed(1)+' '+((a[1]+b[1])/2).toFixed(1);}return d;}
var seed=1;
function ringPath(w,h,s){
  var px=Math.min(22,11+w*.02),py=8,rx=w/2+px,ry=h/2+py,p=[],a0=-2.2+rnd(s)*.5,n=44,turn=Math.PI*2*1.07;
  for(var i=0;i<=n;i++){var u=i/n,a=a0-u*turn,c=Math.cos(a),q=Math.sin(a),e=.78,k=1+.03*Math.sin(a*2+s)+.05*(u-.5);
    p.push([w/2+rx*k*(c<0?-1:1)*Math.pow(Math.abs(c),e),h/2+ry*k*(q<0?-1:1)*Math.pow(Math.abs(q),e)]);}
  return smooth(p);
}
function linePath(w,h,s){
  var y=h*.54,p=[],n=Math.max(4,Math.round(w/60));
  for(var i=0;i<=n;i++)p.push([w+9-(w+18)*i/n,y+(rnd(s+i)-.5)*7+(i/n-.5)*-6]);
  return smooth(p);
}
var CLR=function(e,on){return HAND.INK[e.dataset.c||(on||'red')];},dark=function(e){return !!e.closest('.blue,.dark')&&!e.closest('.idc,.qr');};
function ink(e,kind){
  var w=e.offsetWidth,h=e.offsetHeight;if(!w||e['_'+kind])return e['_'+kind];
  var v=HAND.el('svg',{'class':'ink '+kind,'aria-hidden':'true',width:w,height:h,viewBox:'0 0 '+w+' '+h}),c=CLR(e,dark(e)?'yel':'red');
  var d=HAND.el('path',kind==='hl'?{d:linePath(w,h*1.08,seed+=3),stroke:'#FFDD2E','stroke-width':h*.8,'stroke-linecap':'butt'}:{d:kind==='ring'?ringPath(w,h,seed+=3):linePath(w,h,seed+=3),stroke:c,'stroke-width':kind==='ring'?8:9},v);
  if(kind==='hl')e.insertBefore(v,e.firstChild);else e.appendChild(v);d._c=c;return e['_'+kind]=d;
}
function rub(e,kind){if(e['_'+kind]){e['_'+kind].parentNode.remove();e['_'+kind]=null;}}
function inkJob(kind,o,tool){return{o:o,undo:function(e){rub(e,kind);},done:function(e){ink(e,kind);},make:function(e){var d=ink(e,kind);if(!d)return[];HAND.hidePath(d);return[HAND.path(d,{tool:tool,color:d._c,v:kind==='hl'?1.3:.85})];}};}
var cls=function(c){return{undo:function(e){e.classList.remove(c,'q');},done:function(e){e.classList.add(c,'q');}};};
/* what a click can do. o: the order inside one click, unless the element carries data-o */
var JOB={
  lens:{o:5,undo:function(){},done:function(){},make:function(e){return[HAND.lens(e)];}},
  erase:{o:10,undo:function(e){e.classList.remove('off');},done:function(e){e.classList.add('off');},make:function(e){return[HAND.erase(e,function(){e.classList.add('off');})];}},
  hl:inkJob('hl',12,'hl'),strike:inkJob('strike',14,'marker'),
  drop:{o:16,undo:cls('dropped').undo,done:cls('dropped').done,make:function(e){return[HAND.act(+(e.dataset.ms||420),function(){e.classList.add('dropped');})];}},
  cut:{o:20,undo:function(e){e.parentNode.classList.remove('cutup');},done:function(e){e.parentNode.classList.add('cutup');},make:function(e){return[HAND.cut(e,function(){e.parentNode.classList.add('cutup');}),HAND.act(700)];}},
  mv:{o:22,undo:function(e){e.classList.remove('moved');},done:function(e){e.classList.add('moved');},make:function(e){return[HAND.act(1500,function(){e.classList.add('moved');})];}},
  out:{o:24,undo:function(e){e.classList.remove('off');},done:function(e){e.classList.add('off');},make:function(e){return[HAND.act(60,function(){e.classList.add('off');})];}},
  p:{o:30,undo:HAND.hidePath,done:HAND.showPath,make:function(e){var j=[HAND.path(e,{tool:e.dataset.tool||'pencil',color:e.getAttribute('stroke'),v:+(e.dataset.v||.8)})];if(e.dataset.ruler!==undefined){var u=HAND.rule(e);return[u[0],j[0],u[1]];}return j;}},
  w:{o:40,undo:function(e){$('path',e).forEach(HAND.hidePath);},done:function(e){$('path',e).forEach(HAND.showPath);},make:function(e){var c=e._c,t=e.dataset.tool||'marker';return $('path',e).map(function(p){return HAND.path(p,{tool:t,color:c,txt:1});});}},
  show:{o:50,undo:function(e){e.classList.remove('on');},done:function(e){e.classList.add('on');},make:function(e){return[HAND.act(+(e.dataset.ms||260),function(){e.classList.add('on');})];}},
  ring:inkJob('ring',60,'marker'),
  stamp:{o:70,undo:function(e){e.classList.remove('on');},done:function(e){e.classList.add('on');},make:function(e){return[HAND.stamp(e,function(){e.classList.add('on');})];}}
};
/* handwriting: <span data-w="step" data-t="text" data-z="size"> in the page, or <g data-w data-x data-y data-a> inside a drawing */
$('[data-w]').forEach(function(e){
  var t=e.dataset.t,s=+e.dataset.z,c=e._c=CLR(e,dark(e)?'yel':'red'),f=+(e.dataset.f||0);
  if(e.namespaceURI===HAND.el('g',{}).namespaceURI){HAND.write(e,t,s,c,+e.dataset.x,+e.dataset.y,e.dataset.a||'start',f);return;}
  var w=HAND.width(t,s)+s*.24,v=HAND.el('svg',{width:w.toFixed(1),height:(s*2).toFixed(1),viewBox:(-s*.12).toFixed(1)+' '+(-s*1.5).toFixed(1)+' '+w.toFixed(1)+' '+(s*2).toFixed(1),'aria-hidden':'true'},e);
  v.style.verticalAlign=(-s*.5).toFixed(1)+'px';HAND.write(v,t,s,c,0,0,'start',f);
});
var REG=slides.map(function(s){var out=[];['lens','erase','hl','strike','drop','cut','mv','out','p','w','ring','stamp'].forEach(function(n){$('[data-'+n+']',s).forEach(function(e){out.push({n:n,e:e,k:+e.dataset[n],o:+(e.dataset['o'+n.charAt(0).toUpperCase()+n.slice(1)]||e.dataset.o||JOB[n].o),on:false});});});
  $('[data-s][data-o]',s).forEach(function(e){out.push({n:'show',e:e,k:+e.dataset.s,o:+e.dataset.o,on:false});});
  out.forEach(function(r,i){r.i=i;JOB[r.n].undo(r.e);});return out;});
function marks(i,k,quiet){
  var jobs=[];REG[i].forEach(function(r){var on=r.k<=k;if(on===r.on)return;r.on=on;if(!on)JOB[r.n].undo(r.e);else if(quiet)JOB[r.n].done(r.e);else jobs.push(r);});
  jobs.sort(function(a,b){return a.o-b.o||(a.e===b.e?a.i-b.i:a.e.compareDocumentPosition(b.e)&4?-1:1);});
  var list=[];jobs.forEach(function(r){list=list.concat(JOB[r.n].make(r.e));});HAND.run(list);
}

/* slide specific drawing */
var HOOK={
  hundred:function(k,s,quiet){var g=+s.querySelector('input').value,u=s.querySelector('.gu');u.hidden=!GUESS;u.querySelector('b').textContent=g;$('.men use',s).forEach(function(e,i){clearTimeout(e._t);var y=k>=1&&i<12;e.setAttribute('class',y&&(quiet||calm||s.dataset.was>=1)?'yes':i<g&&(k<1||GUESS)?'g':k>=1?'no':'');if(y&&!quiet&&!calm&&!(s.dataset.was>=1))e._t=setTimeout(function(){e.setAttribute('class','yes');},120+i*105);});s.dataset.was=k;},
  /* the vote of the room is kept, and comes back after the ceiling moves */
  bunching:function(k,s){$('[data-vote]',s).forEach(function(b){var on=b.dataset.vote===VOTE;b.setAttribute('aria-pressed',on);if(!on)rub(b,'ring');else if(b.offsetWidth)ink(b,'ring');});},
  ceiling:function(k,s){var b=document.querySelector('[data-vote="'+VOTE+'"]'),r=s.querySelector('.rv');r.hidden=!b;if(b)r.querySelector('b').textContent=plain(b);},
  /* the slides that were already shown run back, down to the one with the warning */
  rewind:function(k,s){
    var f=s.querySelector('.film'),r=f.firstChild;if(reading||k>0)return;
    if(!r.firstChild)['ceiling','wrong','finding','bunching','data'].forEach(function(id){
      var i=slides.findIndex(function(x){return x.id===id;}),o=slides[i],c;$('[data-s]',o).forEach(function(e){e.classList.add('on','q');});$('[data-on]',o).forEach(function(e){e.classList.toggle('lit',e.dataset.on.split(',').indexOf(String(steps[i]))>=0);});marks(i,steps[i],true);
      c=o.querySelector('.canvas').cloneNode(true);$('[data-on]:not(.lit),.tools',c).forEach(function(e){e.remove();});
      [c].concat($('*',c)).forEach(function(e){e.removeAttribute('id');STEP.concat('o').forEach(function(a){e.removeAttribute('data-'+a);});});
      c.inert=true;var d=document.createElement('div');d.className='fr '+o.className.replace(/slide|cur|was|back/g,'');d.innerHTML='<b>'+(i+1)+'</b>';d.appendChild(c);r.appendChild(d);});
    r.classList.remove('run');void r.offsetWidth;r.classList.add('run');},
  checks5:function(k,s){
    var c=s.querySelector('.clk'),t=c.querySelector('text'),a=Date.now();clearInterval(c._i);c.classList.remove('run','over');t.textContent='30';if(k>0||reading)return;
    void c.getBoundingClientRect();c.classList.add('run');c._i=setInterval(function(){var l=Math.max(0,30-Math.floor((Date.now()-a)/1000));t.textContent=l;if(!l||slides[cur]!==s)clearInterval(c._i);if(!l)c.classList.add('over');},250);}
};
var GUESS=false,VOTE='';try{VOTE=sessionStorage.getItem('vote')||'';}catch(e){}
function vote(v){VOTE=v;try{sessionStorage.setItem('vote',v);}catch(e){}}

function countUp(el){
  var to=+el.dataset.count,suf=el.dataset.suf||'',f=function(v){return Math.round(v).toLocaleString('en-US')+suf;};
  cancelAnimationFrame(el._r);if(calm||reading){el.textContent=f(to);return;}
  var a=performance.now();(function t(n){var p=Math.min(1,Math.max(0,(n-a)/900));el.textContent=f(to*(1-Math.pow(1-p,3)));if(p<1)el._r=requestAnimationFrame(t);})(a);
}
function paint(i,k,quiet){
  var s=slides[i],fresh=[];quiet=quiet||calm||reading;HAND.finish();s.dataset.step=k;
  $('[data-s]',s).forEach(function(e){var on=+e.dataset.s<=k;if(e.dataset.o){if(on&&!e.classList.contains('on'))fresh.push(e);return;}if(on&&!e.classList.contains('on')){fresh.push(e);e.classList.toggle('q',!!quiet);if(!quiet)$('[data-count]',e).forEach(countUp);}e.classList.toggle('on',on);});
  $('[data-h]',s).forEach(function(e){e.classList.toggle('lit',+e.dataset.h<=k);});
  $('[data-on]',s).forEach(function(e){var on=e.dataset.on.split(',').indexOf(String(k))>=0;if(on&&!e.classList.contains('lit'))fresh.push(e);e.classList.toggle('lit',on);});
  marks(i,k,quiet);
  if(HOOK[s.id])HOOK[s.id](k,s,quiet);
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
  slides[i].classList.remove('was');if(!i&&cur>0)vote('');cur=i;st[i]=Math.max(0,Math.min(steps[i],k||0));
  $('[data-s]',slides[i]).forEach(function(e){e.classList.remove('on');});HAND.mount(slides[i].querySelector('.canvas'));delete slides[i].dataset.was;marks(i,-1,true);void slides[i].offsetWidth;
  slides[i].classList.add('cur');slides[i].classList.toggle('back',st[i]>0);paint(i,st[i],st[i]>0);ui();
  say('שקופית '+(i+1)+' מתוך '+slides.length+': '+slides[i].dataset.title);
}
function plain(e){var c=e.cloneNode(true);c.querySelectorAll('[hidden],[aria-hidden=true],[data-s]:not(.on):not([data-o])').forEach(function(x){x.remove();});c.querySelectorAll('br,p,h3,li,td,th,div,b,span,button').forEach(function(x){x.after(' ');});return c.textContent.trim().replace(/\s+/g,' ').replace(/ ([.,?!:])/g,'$1');}
function step(k){st[cur]=k;var f=paint(cur,k);ui();var t=slides[cur].dataset['say'+k]||f.map(plain).filter(Boolean).join('. ').replace(/([.?!:]״?)\. /g,'$1 ');if(t)say(t.slice(0,400));}
function next(){if(HAND.busy()){HAND.finish();return;}if(t0===null&&cur===0)t0=Date.now();if(st[cur]<steps[cur])step(st[cur]+1);else if(cur<slides.length-1)go(cur+1,0);}
function redo(){var k=st[cur];if(k){paint(cur,k-1,true);paint(cur,k);}}
var PACE=[['רגיל',1],['איטי',.6],['מהיר',1.9]],pace=0;
function setPace(){pace=(pace+1)%PACE.length;HAND.rate=PACE[pace][1];$('.pace').forEach(function(b){b.textContent='קצב הכתיבה: '+PACE[pace][0];});}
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
  var nx=st[cur]<steps[cur]?(steps[cur]-st[cur]===1?'עוד שלב אחד':'עוד '+(steps[cur]-st[cur])+' שלבים')+' בשקופית הזו':(slides[cur+1]?'השקופית הבאה: '+slides[cur+1].dataset.title:'סוף ההרצאה');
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
  else if(c==='KeyP')setPace();else if(c==='KeyW')redo();
  else if(c==='KeyB'||k==='.')stage.classList.toggle('black');
  else if(/^[123]$/.test(k)&&slides[cur].id==='bunching'&&st[cur]>1)document.querySelector('[data-vote="'+k+'"]').click();
  else if(c==='KeyN'&&NOTES)openNotes();else if(k==='?'||c==='KeyH')dlg('help');
  else hit=false;
  if(hit)e.preventDefault();
}
document.addEventListener('keydown',keys);
stage.addEventListener('click',function(e){if(reading||e.target.closest('a,button,input,label'))return;next();});
var tx=null;stage.addEventListener('touchstart',function(e){tx=e.target.closest('input')?null:e.touches[0].clientX;},{passive:true});
stage.addEventListener('touchend',function(e){if(tx===null||reading)return;var d=e.changedTouches[0].clientX-tx;tx=null;if(Math.abs(d)>60){e.preventDefault();if(d>0)next();else prev();}});
$('[data-do]').forEach(function(b){b.addEventListener('click',function(){({next:next,prev:prev,full:full,toc:function(){dlg('toc');},help:function(){dlg('help');},read:function(){mode(true);scrollTo(0,0);},play:function(){mode(false);},notes:openNotes,pace:setPace,redo:redo})[b.dataset.do]();});});
var gi=document.querySelector('#hundred input');if(gi){gi.addEventListener('input',function(){GUESS=true;document.querySelector('#hundred output').textContent=gi.value;HOOK.hundred(st[cur],slides[cur]);});gi.addEventListener('pointerup',function(){setTimeout(function(){gi.blur();},0);});}
$('[data-vote]').forEach(function(b){b.addEventListener('click',function(e){if(e.detail>1)return;vote(VOTE===b.dataset.vote?'':b.dataset.vote);HOOK.bunching(st[cur],slides[cur]);b.blur();});});
$('dialog .x').forEach(function(b){b.addEventListener('click',function(){b.closest('dialog').close();});});
if(!NOTES)$('.priv').forEach(function(e){e.remove();});
var ol=document.querySelector('#toc ol');slides.forEach(function(s,i){var li=document.createElement('li'),b=document.createElement('button');b.innerHTML='<b>'+(i+1)+'</b><span></span>';b.lastChild.textContent=s.dataset.title;b.addEventListener('click',function(){document.getElementById('toc').close();go(i,0);});li.appendChild(b);ol.appendChild(li);});
var idle;function wake(){root.classList.remove('idle');document.querySelector('.ui').classList.remove('idle');clearTimeout(idle);idle=setTimeout(function(){root.classList.add('idle');document.querySelector('.ui').classList.add('idle');},2500);}
addEventListener('mousemove',wake);addEventListener('keydown',function(){});wake();
addEventListener('beforeprint',function(){slides.forEach(function(s,i){paint(i,steps[i],true);});});
addEventListener('afterprint',function(){if(!reading)paint(cur,st[cur],true);});

function hash(h){var m=/^#(\d+)(?:\.(\d+|e))?$/.exec(h||location.hash);if(!m)return false;var i=+m[1]-1;if(cur===i&&String(st[i])===(m[2]||'0'))return true;go(i,m[2]==='e'?steps[Math.min(i,steps.length-1)]:+(m[2]||0));return true;}
addEventListener('hashchange',function(){if(!reading)hash();});
if(document.fonts&&document.fonts.ready)document.fonts.ready.then(function(){slides.forEach(function(s,i){if(reading||i===cur){marks(i,-1,true);marks(i,reading?steps[i]:st[i],true);}});});
window.DECK={busy:HAND.busy,finish:HAND.finish,go:go,next:next,prev:prev,steps:steps,slides:slides,mode:mode};
var phone=matchMedia('(max-width:800px)').matches&&!Q.has('play');
/* go(0) inside mode() rewrites the address, so the requested slide is read first */
var asked=location.hash;
mode(Q.has('read')||(phone&&!asked));
if(!reading&&asked)hash(asked);
fit();
})();
