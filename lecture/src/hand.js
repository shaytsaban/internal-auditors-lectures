/* The hand: pencil, marker, highlighter, ruler, eraser, scissors, magnifier and stamp, visible on the slide while they work.
   Handwriting is drawn stroke by stroke from the glyph table (no font). Taken from the course boards of Dr. Shay Tsaban, 2026.
   One click starts a queue; the tools take the jobs one after the other. A click while they work completes the step. */
var HAND=(function(){
'use strict';
var NS='http://www.w3.org/2000/svg';
/* letters: [width, stroke, stroke...], body from 0 to 10 */
var F={'א':[7,'M.5 .5L6.5 10','M6 0C6.4 2.5 5.6 4 4 5.3','M3 4.5C1.2 6 .8 8 1 10'],'ב':[6.6,'M.8 .6C4 0 5.2 .8 5.2 3L5.2 9.7','M0 9.9L6.6 9.7'],'ג':[4.8,'M1 .4C3 0 3.8 .8 3.8 2.5L4.2 10','M3.9 6.2L.6 10'],'ד':[6.4,'M0 .7L6.4 .4','M5.2 .5L5.2 10'],
'ה':[6.4,'M.2 .6L4.6 .4C6 .5 6 1.5 6 3L6 10','M.9 4.2L.7 10'],'ו':[2.2,'M.3 .6C1.6 .2 1.9 1 1.9 2.5L1.9 10'],'ז':[3.4,'M0 .9L3.4 .3','M1.8 .7C2.6 4 1.6 6 1.8 10'],'ח':[6.4,'M.6 10L.6 .6L4.6 .5C5.9 .5 6 1.3 6 3L6 10'],
'ט':[6.8,'M.8 .3C.2 3 .2 7 1 9C2.2 10.4 5.4 10.3 6 8.4C6.8 5 6.6 1.6 4.8 .6C3.6 .2 2.8 1.2 3 2.8'],'י':[1.9,'M.3 .4C1.7 .2 1.8 1 1.5 4.2'],'כ':[5.6,'M.4 .5C4.4 0 5.6 2 5.6 5C5.6 8.4 4 10.2 .3 9.8'],'ך':[5.3,'M.2 .6L4 .4C5.2 .5 5.2 1.4 5.2 3L5.2 14'],
'ל':[5.4,'M.8 -4.5L.8 .5L4.4 .5C5.7 1 5.2 3.4 4.6 5C4 7 3 8.6 2.2 10.2'],'מ':[6.9,'M.4 10C1 6 1.6 3.4 2.8 1.4C4.2 -.4 6.6 .4 6.6 3.4L6.6 9.8L3.6 9.8','M.3 .3L2 3.2'],'ם':[6.4,'M.6 .5L6 .5L6 9.8L.7 9.8L.7 .5'],'נ':[3.9,'M1 .5C3 .2 3.6 1 3.6 3L3.6 9.8L.2 9.8'],
'ן':[2.2,'M.3 .6C1.6 .2 1.9 1 1.9 2.5L1.9 14'],'ס':[6.5,'M.2 .5L4 .5C6.4 1 6.6 4 6 6.4C5.2 9.4 3.6 10 2.8 9.8C1 9.2 .4 5 1.2 .6'],'ע':[6.3,'M.6 .3L3 8.2','M5.9 .3C6 4 5 7.4 3.4 9C2.4 10.2 1.2 10.8 0 11'],'פ':[6.2,'M2.8 5.3C1 5.4 .4 4.6 .5 2.6C.7 .8 2.2 .3 3.4 .4C5.6 .6 6 2.4 6 5C6 8.4 4.8 10 .4 9.8'],
'ף':[5.8,'M2.8 5.3C1 5.4 .4 4.4 .5 2.6C.7 .8 2.2 .3 3.4 .4C5.4 .6 5.6 1.8 5.6 4L5.6 14'],'צ':[6.2,'M.6 .4C1.8 3 4 5.6 5.7 9.8L.3 9.8','M5.9 .3C6 3 5.2 4.6 3.7 5.4'],'ץ':[5.6,'M.6 .4C1.4 3 2.4 4.6 2.7 6L2.7 14','M5.4 .3C5.4 3 4.4 4.8 2.7 5.8'],
'ק':[6,'M.2 .5L4.6 .4C6 .6 6.1 2 5.6 4.4C5.2 6.6 4.2 8.6 3 10','M.9 4L.9 14'],'ר':[5.2,'M.2 .6L3.4 .4C5 .5 5.1 1.6 5.1 3.4L5.1 10'],'ש':[7.6,'M.5 .4C.6 4 1 8 1.8 9.8C4.6 9.8 6.8 7 7.2 .4','M3.8 .4C3.9 3 3 5.4 1.3 6.6'],'ת':[6.8,'M1.4 .5L5 .4C6.4 .5 6.4 1.6 6.4 3.4L6.4 10','M1.9 .6C2 5 2 8 1.6 9C1.2 9.9 .6 9.9 0 9.8'],
'0':[6,'M3.4 -2C.6 -2 .2 2 .3 4.5C.4 8 1.4 10 3.2 10C5.4 10 6 7 5.9 4C5.8 .6 5.2 -2 3.2 -2'],'1':[3.2,'M.3 .8L2.4 -2L2.4 10'],'2':[5.9,'M.5 .6C.8 -1.4 2.2 -2 3.2 -2C5.2 -1.9 5.8 -.2 5.2 1.8C4.4 4.4 2 6.8 .4 9.8L5.9 9.8'],'3':[5.4,'M.6 -1.2C2 -2.4 5 -2.2 5 .6C5 2.6 3.4 3.5 2 3.6C4.2 3.6 5.6 4.8 5.4 7C5.2 10.4 1.6 10.6 .2 8.8'],
'4':[6,'M3.8 -2L.3 6.4L6 6.4','M4.4 2.6L4.4 10'],'5':[5.6,'M1.2 -1.9L.8 3.4C2.4 2.4 5.6 2.8 5.5 6.2C5.4 9.8 2 10.8 .2 8.9','M1.2 -1.9L5.2 -2'],'6':[5.6,'M4.6 -2C2 -.6 .4 3 .4 6.2C.4 9 1.6 10.1 3 10C5 9.8 5.7 8 5.5 6.2C5.2 4 3.6 3.4 2.4 3.9C1.2 4.4 .5 5.6 .5 7'],'7':[5.4,'M.3 -1.8L5.4 -1.9C3.8 1.6 2.6 5 2 10'],
'8':[5.5,'M4.8 -.6C3.8 -2.4 .8 -2.2 .8 .4C.8 3 5.4 3.8 5.4 7C5.3 10.6 .3 10.8 .3 7.2C.4 4.2 4.8 3 4.9 .4C4.9 -.2 4.8 -.4 4.6 -.8'],'9':[5.3,'M5 .6C4.4 -2.2 .5 -2.6 .5 1.2C.5 4.6 4.6 4.6 5 1.4C5.2 4 5 7.4 4 10'],
',':[1.6,'M1.1 8.8C1.4 10.4 .9 11.4 .2 12.4'],'.':[1.6,'M.7 9.4L.9 9.9'],'?':[5,'M.5 .4C.8 -2.6 5 -2.6 4.8 .6C4.6 3 2.5 3.6 2.5 6.6','M2.5 9.5L2.6 9.9'],'%':[7.2,'M6.4 -1.6L.8 9.8','M1.8 -1.6C.2 -1.6 .2 2 1.8 2C3.4 2 3.4 -1.6 1.8 -1.6','M5.6 6.2C4 6.2 4 9.8 5.6 9.8C7.2 9.8 7.2 6.2 5.6 6.2'],
'+':[6,'M0 4.6L6 4.6','M3 1.6L3 7.8'],'-':[5.4,'M0 4.8L5.4 4.8'],'=':[6,'M0 3L6 2.9','M0 6.6L6 6.5'],'×':[5.2,'M.4 2.2L5 7.4','M5 2.2L.4 7.4'],'/':[4.4,'M4 -2L.4 11'],'(':[2.6,'M2.4 -3C.2 1 .2 8 2.4 12'],')':[2.6,'M.2 -3C2.4 1 2.4 8 .2 12'],':':[1.6,'M.7 2.6L.9 3','M.7 8.6L.9 9'],'!':[1.6,'M.8 -2L.8 6.6','M.8 9.4L.9 9.9'],'״':[2.4,'M.5 -1.8L.3 1','M2.1 -1.8L1.9 1'],'׳':[1.2,'M.7 -1.8L.4 1'],'✓':[8,'M0 5.6L2.8 9.8L8.4 -2'],'✗':[7,'M.4 -.4L6.6 9.6','M6.6 -.6L.4 9.8']};
var LTR=/\(?[\d?][\d,.]*%?\)?(?: [-+=×\/] \(?[\d?][\d,.]*%?\)?)*/g;
var seed=7;function rnd(){seed=(seed*16807)%2147483647;return seed/2147483647-.5;}
function el(n,a,p){var e=document.createElementNS(NS,n);for(var k in a)e.setAttribute(k,a[k]);if(p)p.appendChild(e);return e;}
function layout(t,s){
  var runs=[],heb=/[א-ת]/.test(t),u=s/10,gap=1.9*u,sp=5*u,m,a=0;
  if(!heb)runs.push([1,t]);else{LTR.lastIndex=0;while((m=LTR.exec(t))){var k=m[0],i=m.index;if(k.slice(-1)===')'&&k.indexOf('(')<0)k=k.slice(0,-1);if(/[.,]$/.test(k))k=k.slice(0,-1);LTR.lastIndex=i+k.length;if(i>a)runs.push([0,t.slice(a,i)]);runs.push([1,k]);a=i+k.length;}if(a<t.length)runs.push([0,t.slice(a)]);}
  var W=function(c){return c===' '?sp-gap:(F[c]||F['?'])[0]*u;},wid=function(r){return Array.from(r).reduce(function(q,c){return q+W(c)+gap;},0);},w=0;
  runs.forEach(function(r){w+=wid(r[1]);});return{runs:runs,u:u,gap:gap,W:W,wid:wid,w:w-gap,heb:heb};
}
/* text -> strokes, the base line at 0 and the left edge at 0 */
function strokes(t,s){
  var L=layout(t,s),out=[],X=0,R=L.w;seed=Array.from(t).reduce(function(a,c){return a+c.charCodeAt(0)*7;},s*3)%99991+3;
  function put(c,px){if(c===' ')return;var g=F[c];if(!g){console.error('no glyph: '+c+' in '+t);return;}
    var dy=rnd()*s*.07,rot=rnd()*4.5,k=L.u*(1+rnd()*.06);
    g.slice(1).forEach(function(d){out.push({d:d,k:k,tf:'translate('+px.toFixed(1)+' '+(-s+dy).toFixed(1)+') rotate('+rot.toFixed(1)+' '+(g[0]*L.u/2).toFixed(1)+' '+s/2+') scale('+k.toFixed(3)+')'});});}
  if(!L.heb)Array.from(t).forEach(function(c){put(c,X);X+=L.W(c)+L.gap;});
  else L.runs.forEach(function(r){
    if(r[0]){var w=L.wid(r[1]),q=R-w+L.gap;Array.from(r[1]).forEach(function(c){put(c,q);q+=L.W(c)+L.gap;});R-=w;}
    else Array.from(r[1]).forEach(function(c){var m=c==='('?')':c===')'?'(':c;R-=L.W(m);put(m,R);R-=L.gap;});});
  return{list:out,w:L.w};
}
/* writes the paths of a text into a group; every path starts hidden */
function write(g,t,s,color,x,y,anchor,fat){
  var o=strokes(t,s),x0=x-(anchor==='end'?o.w:anchor==='middle'?o.w/2:0),h=el('g',{transform:'translate('+x0.toFixed(1)+' '+y+')',fill:'none',stroke:color,'stroke-linecap':'round','stroke-linejoin':'round'},g);
  o.list.forEach(function(q){el('path',{d:q.d,transform:q.tf,'stroke-width':(Math.max(3.4,s*(fat||.142))/q.k).toFixed(2)},h);});
  return o.w;
}

/* ---------- what the tools look like; the working point is at 0,0 ---------- */
var LOOK={
  pencil:'<g class="sh"><path d="M0 0L30 -11L226 -12Q240 0 226 12L30 11Z"/></g><g class="bd"><path d="M0 0L36 -14L36 14Z" fill="#F3D9B1"/><path class="ik" d="M0 0L13 -5L13 5Z"/><path d="M36 -14Q30 -9 36 -5Q30 0 36 5Q30 9 36 14L206 14L206 -14Z" fill="#FFDD2E" stroke="#12141A" stroke-width="2.5"/><path d="M36 -5H206M36 5H206" stroke="#12141A" stroke-width="1.6" opacity=".45"/><rect x="206" y="-14" width="17" height="28" fill="#C3CAD6" stroke="#12141A" stroke-width="2.5"/><rect x="223" y="-14" width="26" height="28" rx="8" fill="#EF8F9C" stroke="#12141A" stroke-width="2.5"/></g>',
  marker:'<g class="sh"><path d="M0 0L34 -14L232 -19Q246 0 232 19L34 14Z"/></g><g class="bd"><path class="ik" d="M0 0L6 -7L28 -11L28 11L6 7Z"/><path d="M28 -13L52 -20L52 20L28 13Z" fill="#E4E7ED" stroke="#12141A" stroke-width="2.5"/><rect x="52" y="-21" width="168" height="42" rx="5" fill="#FDFDFC" stroke="#12141A" stroke-width="2.5"/><rect class="ik" x="78" y="-21" width="98" height="42"/><rect class="ik" x="220" y="-18" width="20" height="36" rx="6"/></g>',
  hl:'<g class="sh"><path d="M0 0L34 -18L218 -25Q230 0 218 25L34 18Z"/></g><g class="bd"><path d="M0 -4L8 -15L30 -17L30 17L4 12Z" fill="#FFDD2E" stroke="#12141A" stroke-width="2.5"/><path d="M30 -20L56 -28L56 28L30 20Z" fill="#E4E7ED" stroke="#12141A" stroke-width="2.5"/><rect x="56" y="-29" width="164" height="58" rx="8" fill="#FFDD2E" stroke="#12141A" stroke-width="2.5"/><rect x="86" y="-29" width="70" height="58" fill="#FDFDFC" stroke="#12141A" stroke-width="2.5"/></g>',
  eraser:'<g class="sh"><rect x="-26" y="-18" width="150" height="66" rx="10"/></g><g class="bd"><rect x="-30" y="-34" width="62" height="66" rx="12" fill="#EF8F9C" stroke="#12141A" stroke-width="2.5"/><rect x="20" y="-34" width="104" height="66" rx="6" fill="#1E3FE0" stroke="#12141A" stroke-width="2.5"/><path d="M34 -34V32M108 -34V32" stroke="#fff" stroke-width="5"/></g>',
  scissors:'<g class="bd"><g class="b1"><path d="M-46 -2L78 -9L86 8L4 6Z" fill="#DDE2EA" stroke="#12141A" stroke-width="2.5"/><path d="M78 -9Q120 -8 138 18" fill="none" stroke="#D3182A" stroke-width="17" stroke-linecap="round"/><ellipse cx="170" cy="36" rx="38" ry="26" fill="none" stroke="#D3182A" stroke-width="15"/></g><g class="b2"><path d="M-46 2L78 9L86 -8L4 -6Z" fill="#C9D0DB" stroke="#12141A" stroke-width="2.5"/><path d="M78 9Q120 8 138 -18" fill="none" stroke="#D3182A" stroke-width="17" stroke-linecap="round"/><ellipse cx="170" cy="-36" rx="38" ry="26" fill="none" stroke="#D3182A" stroke-width="15"/></g><circle cx="80" cy="0" r="6" fill="#12141A"/></g>',
  lens:'<g class="bd"><path d="M84 84L196 196" stroke="#12141A" stroke-width="34" stroke-linecap="round"/><path d="M104 104L190 190" stroke="#FFDD2E" stroke-width="20" stroke-linecap="round"/><circle r="122" fill="#1E3FE0" fill-opacity=".09" stroke="#12141A" stroke-width="15"/><path d="M-84 -46A96 96 0 0 1 -30 -92" fill="none" stroke="#fff" stroke-width="10" stroke-linecap="round"/></g>',
  stamp:'<g class="bd"><rect x="-150" y="-54" width="300" height="50" rx="8" fill="#D3182A" stroke="#12141A" stroke-width="3"/><path d="M-118 -54Q-112 -92 -58 -96H58Q112 -92 118 -54Z" fill="#8A5A34" stroke="#12141A" stroke-width="3"/><path d="M-30 -96Q-20 -140 -34 -168H34Q20 -140 30 -96Z" fill="#8A5A34" stroke="#12141A" stroke-width="3"/><circle cy="-206" r="54" fill="#A66D42" stroke="#12141A" stroke-width="3"/></g>'};
var ANG={pencil:38,marker:36,hl:34,eraser:-14,scissors:0,lens:0,stamp:0},INK={ink:'#12141A',red:'#D3182A',blue:'#1E3FE0',yel:'#FFDD2E',white:'#fff',grey:'#8A93A6'};
var layer=null,node={},ruler=null,q=[],raf=0,last=0,at=null,now='',clock=0,hide=0,H={rate:1};
function build(){
  layer=el('svg',{'class':'tools',viewBox:'0 0 1920 1080',width:1920,height:1080,'aria-hidden':'true'});
  ruler=el('g',{'class':'tl rl'},layer);
  for(var k in LOOK){var g=el('g',{'class':'tl '+k},layer);g.innerHTML=LOOK[k];node[k]=g;}
}
H.mount=function(c){if(!layer)build();H.clear();c.appendChild(layer);};
function map(e){var m=e.getScreenCTM(),n=layer.getScreenCTM();return m&&n?n.inverse().multiply(m):null;}
function pt(e,l){var p=e.getPointAtLength(l),k=map(e);return k?[k.a*p.x+k.c*p.y+k.e,k.b*p.x+k.d*p.y+k.f]:[0,0];}
function box(e){var a=e.getBoundingClientRect(),b=layer.getBoundingClientRect(),z=1920/b.width;return{x:(a.left-b.left)*z,y:(a.top-b.top)*z,w:a.width*z,h:a.height*z};}
function show(t){if(now!==t){if(now&&node[now])node[now].style.display='none';now=t;if(t)node[t].style.display='block';}if(t){clearTimeout(hide);node[t].style.opacity=1;}}
function move(t,x,y,up,o){
  show(t);var g=node[t],a=ANG[t]+(t==='pencil'||t==='marker'||t==='hl'?Math.sin(clock/95)*(up?1:2.4)+up*.3:0),b=g.querySelector('.bd'),s=g.querySelector('.sh');
  if(o&&o.color&&g._c!==o.color){g._c=o.color;[].forEach.call(g.querySelectorAll('.ik'),function(e){e.setAttribute('fill',o.color);});}
  b.setAttribute('transform','translate('+x.toFixed(1)+' '+(y-up).toFixed(1)+') rotate('+a.toFixed(1)+')'+(o&&o.zoom?' scale('+o.zoom.toFixed(3)+')':''));
  if(s)s.setAttribute('transform','translate('+(x+9+up*.7).toFixed(1)+' '+(y+11+up*.6).toFixed(1)+') rotate('+(a-3).toFixed(1)+')');at=[x,y];
}
function rest(){clearTimeout(hide);hide=setTimeout(function(){if(q.length)return;if(now)node[now].style.opacity=0;at=null;setTimeout(function(){if(!q.length)show('');},260);},420);}
function ease(u){return u*u*(3-2*u);}

/* ---------- jobs ---------- */
H.hidePath=function(e){e.style.opacity=0;};
H.showPath=function(e){e.style.opacity='';e.style.strokeDasharray=e.dataset.dash||'none';e.style.strokeDashoffset=0;};
H.path=function(e,o){
  var L=e.getTotalLength(),m=map(e),k=m?Math.sqrt(Math.abs(m.a*m.d-m.b*m.c)):1,n=L*k;o=o||{};
  return{pen:o.tool||'marker',color:o.color,txt:o.txt,ink:1,ms:Math.max(o.txt?52:150,n/(o.v||(o.txt?.72:.8))),from:function(){return pt(e,0);},
    start:function(){e.style.strokeDasharray=L+' '+(L+9);e.style.strokeDashoffset=L;e.style.opacity=1;},
    step:function(u){var z=this.ms>240?.35*u+.65*ease(u):u;e.style.strokeDashoffset=L*(1-z);var p=pt(e,L*z);move(this.pen,p[0],p[1],0,this);},end:function(){H.showPath(e);if(o.end)o.end();}};
};
H.act=function(ms,fn){return{ms:ms,start:fn};};
H.rule=function(e){
  var a,b,L=0,g=ruler;
  function put(u){var an=Math.atan2(b[1]-a[1],b[0]-a[0])*180/Math.PI,flip=an>90||an<-90;g.style.opacity=u;g.setAttribute('transform','translate('+a[0]+' '+(a[1]+(1-u)*70)+') rotate('+an+')'+(flip?' scale(1 -1)':''));}
  return[{ms:380,start:function(){a=pt(e,0);b=pt(e,e.getTotalLength());L=Math.hypot(b[0]-a[0],b[1]-a[1]);var h='<rect x="-34" y="5" width="'+(L+68)+'" height="74" rx="6" fill="#FFF3B0" fill-opacity=".93" stroke="#12141A" stroke-width="2.5"/>';for(var i=0;i*12<=L;i++)h+='<path d="M'+i*12+' 5V'+(i%10?i%5?19:26:36)+'" stroke="#12141A" stroke-width="2"/>';g.innerHTML=h;g.style.display='block';},step:function(u){put(ease(u));},end:function(){g.style.display='block';put(1);}},
    {ms:300,start:function(){if(!a){a=pt(e,0);b=pt(e,e.getTotalLength());}},step:function(u){put(1-ease(u));},end:function(){g.style.display='none';}}];
};
H.erase=function(e,done){
  var b;return{pen:'eraser',ms:780,from:function(){b=box(e);return[b.x+b.w*.85,b.y+b.h*.25];},start:function(){b=box(e);},
    step:function(u){var w=Math.max(b.w,46),n=5,v=u*n,i=Math.floor(v),f=v-i,x=i%2?f:1-f;move('eraser',b.x+b.w/2+(x-.5)*w,b.y+b.h*(.2+.65*u),0,this);e.style.opacity=1-u*u;},end:function(){e.style.opacity='';done();}};
};
H.cut=function(e,done){
  var L=e.getTotalLength();return{pen:'scissors',ms:1250,from:function(){return pt(e,0);},
    step:function(u){var p=pt(e,L*u),a=11+10*Math.sin(clock/70);move('scissors',p[0],p[1],0,this);var g=node.scissors;g.querySelector('.b1').setAttribute('transform','rotate('+a+' 80 0)');g.querySelector('.b2').setAttribute('transform','rotate('+(-a)+' 80 0)');},end:done};
};
H.lens=function(e){
  var b;return{pen:'lens',ms:1500,from:function(){b=box(e);return[b.x+b.w+90,b.y+b.h/2];},start:function(){b=box(e);},
    step:function(u){var z=u<.15?0:ease((u-.15)/.85);move('lens',b.x+b.w+60-(b.w+60)*z,b.y+b.h/2+Math.sin(u*9)*5,0,this);}};
};
H.stamp=function(e,done){
  var b;return{pen:'stamp',ms:1050,from:function(){b=box(e);return[b.x+b.w/2,b.y-150];},start:function(){b=box(e);},
    step:function(u){var y=u<.45?-150*(1-Math.pow(u/.45,3)):u<.6?0:-190*ease((u-.6)/.4);if(u>=.45&&!this.hit){this.hit=1;done();}move('stamp',b.x+b.w/2,b.y+b.h*.86+y,0,{zoom:1.12});},end:function(){done();}};
};
function tick(t){
  if(!last)last=t;var dt=Math.min(120,t-last)*(H.rate||1);last=t;clock+=dt;
  while(q.length&&dt>0){var o=q[0];
    if(!o.on){o.on=1;o.t=0;if(o.start)o.start();o.pre=0;if(o.from){var f=o.from();if(!at||now!==o.pen)at=[f[0]+150,f[1]+110];var d=Math.hypot(f[0]-at[0],f[1]-at[1]);o.pre=o.txt&&d<160?14+d*.45:(d<22?14:Math.min(420,110+d*.42))*(o.vf||1);o.a=at;o.b=f;}}
    o.t+=dt;
    if(o.t<o.pre){var u=o.t/o.pre,z=ease(u);move(o.pen,o.a[0]+(o.b[0]-o.a[0])*z,o.a[1]+(o.b[1]-o.a[1])*z,Math.sin(Math.PI*u)*Math.min(26,o.pre/9),o);break;}
    var v=Math.min(1,(o.t-o.pre)/o.ms);if(o.step)o.step(v);if(v<1)break;dt=o.t-o.pre-o.ms;if(o.end)o.end();q.shift();
  }
  if(q.length)raf=requestAnimationFrame(tick);else{raf=0;last=0;rest();}
}
H.busy=function(){return q.length>0;};
H.finish=function(){cancelAnimationFrame(raf);raf=0;last=0;var r=q;q=[];r.forEach(function(o){if(!o.on&&o.start)o.start();if(o.end)o.end();});if(ruler)ruler.style.display='none';if(layer)rest();};
H.clear=function(){H.finish();clearTimeout(hide);if(layer){for(var k in node)node[k].style.display='none';now='';at=null;}};
H.run=function(list){
  if(!list.length)return;
  var sum=0;list.forEach(function(o){if(o.ink)sum+=o.ms;});var f=sum>4400?4400/sum:1;list.forEach(function(o){if(o.ink){o.ms*=f;o.vf=list.length>30?.7:1;}});
  q=list;last=0;cancelAnimationFrame(raf);if(document.hidden){H.finish();return;}raf=requestAnimationFrame(tick);
};
H.write=write;H.width=function(t,s){return strokes(t,s).w;};H.INK=INK;H.el=el;H.glyphs=F;H.rnd=rnd;
return H;
})();
