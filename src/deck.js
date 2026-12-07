(function(){
  var Q=new URLSearchParams(location.search);
  var STATIC=Q.has('static'), SHOT=Q.has('shot');
  var root=document.documentElement;
  if(STATIC)root.classList.add('static');
  if(SHOT)root.classList.add('shot');
  var slides=[].slice.call(document.querySelectorAll('.slide'));
  var steps=slides.map(function(s){
    var m=+(s.dataset.steps||0);
    s.querySelectorAll('[data-s],[data-u],[data-h]').forEach(function(e){m=Math.max(m,+(e.dataset.s||0),+(e.dataset.u||0),+(e.dataset.h||0));});
    return m;
  });
  var st=slides.map(function(){return 0;});
  var cur=-1;
  var bar=document.querySelector('.ui .prog i'),cnt=document.querySelector('.ui .cnt'),dots=document.querySelector('.ui .dots');
  var toc=document.querySelector('.toc');

  function fit(){
    var h=SHOT?innerHeight:innerHeight-46;
    root.style.setProperty('--sc',Math.min(innerWidth/1280,h/720));
  }
  addEventListener('resize',fit);fit();

  /* effects */
  function countUp(el){
    var to=parseFloat(el.dataset.count),dec=+(el.dataset.dec||0),pre=el.dataset.pre||'',suf=el.dataset.suf||'';
    var fmt=function(v){return pre+v.toLocaleString('en-US',{minimumFractionDigits:dec,maximumFractionDigits:dec})+suf;};
    if(STATIC){el.textContent=fmt(to);return;}
    var t0=performance.now(),d=+(el.dataset.dur||1100),from=+(el.dataset.from||0);
    cancelAnimationFrame(el._raf);
    (function tick(t){
      var p=Math.min(1,(t-t0)/d);p=1-Math.pow(1-p,3);
      el.textContent=fmt(from+(to-from)*p);
      if(p<1)el._raf=requestAnimationFrame(tick);
    })(t0);
  }
  function typeText(el){
    var full=el.dataset.type;
    clearInterval(el._ti);
    if(STATIC){el.textContent=full;el.classList.remove('caret');return;}
    var i=0,sp=+(el.dataset.speed||16);
    el.textContent='';el.classList.add('caret');
    el._ti=setInterval(function(){
      i+=2;el.textContent=full.slice(0,i);
      if(i>=full.length){clearInterval(el._ti);el.classList.remove('caret');}
    },sp);
  }
  function fx(scope,owner){
    var list=[].slice.call(scope.querySelectorAll('[data-count],[data-type]'));
    if(scope.matches&&scope.matches('[data-count],[data-type]'))list.push(scope);
    list.forEach(function(el){
      var o=el.closest('[data-s]');
      if((o||null)!==(owner||null))return;
      if(el.dataset.count!==undefined)countUp(el);else typeText(el);
    });
  }
  function apply(i,enter){
    var s=slides[i],k=st[i];
    s.dataset.step=k;
    s.querySelectorAll('[data-s]').forEach(function(e){
      var on=+e.dataset.s<=k,was=e.classList.contains('on');
      e.classList.toggle('on',on);
      if(on&&(!was||enter))fx(e,e);
    });
    s.querySelectorAll('[data-u]').forEach(function(e){e.classList.toggle('off',+e.dataset.u<=k);});
    s.querySelectorAll('[data-h]').forEach(function(e){e.classList.toggle('lit',+e.dataset.h<=k&&!(e.dataset.hu&&+e.dataset.hu<=k));});
    s.querySelectorAll('[data-on]').forEach(function(e){e.classList.toggle('lit',e.dataset.on.split(',').indexOf(String(k))>=0);});
    if(enter)fx(s,null);
    var hook=window.HOOKS&&window.HOOKS[s.id];
    if(hook)hook(k,s,STATIC);
    ui();
  }
  function ui(){
    if(!bar)return;
    bar.style.width=((cur+1)/slides.length*100)+'%';
    cnt.textContent=(cur+1)+' מתוך '+slides.length;
    var h='';for(var j=1;j<=steps[cur];j++)h+='<i class="'+(j<=st[cur]?'on':'')+'"></i>';
    dots.innerHTML=h;
    try{history.replaceState(null,'','#'+(cur+1)+(st[cur]?'.'+st[cur]:''));}catch(e){}
  }
  function go(i,k){
    i=Math.max(0,Math.min(slides.length-1,i));
    if(cur>=0&&cur!==i)slides[cur].classList.remove('cur');
    cur=i;st[i]=k==null?0:Math.max(0,Math.min(steps[i],k));
    slides[i].classList.add('cur');
    apply(i,true);
  }
  function next(){if(st[cur]<steps[cur]){st[cur]++;apply(cur,false);}else if(cur<slides.length-1)go(cur+1,0);}
  function prev(){if(st[cur]>0){st[cur]--;apply(cur,false);}else if(cur>0)go(cur-1,steps[cur-1]);}
  window.DECK={go:go,next:next,prev:prev,slides:slides,steps:steps};

  addEventListener('keydown',function(e){
    if(e.metaKey||e.ctrlKey||e.altKey)return;
    var k=e.key;
    if(k==='Escape'){toc.classList.remove('open');return;}
    if(k==='ArrowLeft'||k===' '||k==='PageDown'||k==='Enter'){e.preventDefault();next();}
    else if(k==='ArrowRight'||k==='PageUp'||k==='Backspace'){e.preventDefault();prev();}
    else if(k==='ArrowDown'){e.preventDefault();go(cur+1,0);}
    else if(k==='ArrowUp'){e.preventDefault();go(cur-1,0);}
    else if(k==='Home')go(0,0);
    else if(k==='End')go(slides.length-1,0);
    else if(k==='f'||k==='F'||k==='כ')fs();
    else if(k==='t'||k==='T'||k==='א')toc.classList.toggle('open');
  });
  document.querySelector('.stage').addEventListener('click',function(e){
    if(e.target.closest('a,button,[data-noclick]'))return;
    next();
  });
  function fs(){if(document.fullscreenElement)document.exitFullscreen();else root.requestFullscreen&&root.requestFullscreen();}
  var B=function(id,f){var b=document.getElementById(id);if(b)b.addEventListener('click',function(e){e.stopPropagation();f();});};
  B('bnext',next);B('bprev',prev);B('bfs',fs);B('btoc',function(){toc.classList.toggle('open');});

  /* table of contents */
  var ol=toc.querySelector('ol');
  slides.forEach(function(s,i){
    var li=document.createElement('li');
    if(s.classList.contains('dark'))li.className='sec';
    li.innerHTML='<b>'+(i+1)+'</b><span>'+(s.dataset.title||'')+'</span>';
    li.addEventListener('click',function(){toc.classList.remove('open');go(i,0);});
    ol.appendChild(li);
  });

  /* start */
  function fromHash(){
    var m=/^#(\d+)(?:\.(\d+|e))?/.exec(location.hash);
    if(!m)return go(0,0);
    var i=+m[1]-1;i=Math.max(0,Math.min(slides.length-1,i));
    go(i,m[2]==='e'?steps[i]:+(m[2]||0));
  }
  fromHash();
  addEventListener('hashchange',function(){
    var m=/^#(\d+)(?:\.(\d+|e))?/.exec(location.hash);
    if(m&&(+m[1]-1!==cur||(m[2]&&m[2]!==String(st[cur]))))fromHash();
  });

  /* layout check for the build: ?check */
  if(Q.has('check')){
    var run=function(){
      var out=[];
      slides.forEach(function(s,i){
        go(i,steps[i]);
        var r=s.getBoundingClientRect(),sc=r.width/1280,over=[],maxB=0;
        s.querySelectorAll('*').forEach(function(e){
          if(e.closest('.bleed,svg')&&!e.matches('svg'))return;
          var cs=getComputedStyle(e);
          if(cs.display==='none'||cs.visibility==='hidden'||+cs.opacity===0)return;
          var b=e.getBoundingClientRect();if(!b.width||!b.height)return;
          var L=(b.left-r.left)/sc,R=(b.right-r.left)/sc,Bm=(b.bottom-r.top)/sc,T=(b.top-r.top)/sc;
          if(!e.classList.contains('slide')&&!e.closest('.bleed'))maxB=Math.max(maxB,Bm);
          var tag=e.tagName.toLowerCase()+(e.className&&e.className.baseVal===undefined?'.'+String(e.className).split(' ').join('.'):'');
          if(L<-1.5||R>1281.5||Bm>721.5||T<-1.5)over.push(tag+' ['+[L,T,R,Bm].map(Math.round).join(',')+'] '+(e.textContent||'').trim().slice(0,30));
          if(/^(td|th)$/i.test(e.tagName)&&e.scrollWidth>e.clientWidth+1)over.push('clip '+tag+' '+(e.textContent||'').trim().slice(0,30));
          var p=e.parentElement;
          if(p&&p!==s&&getComputedStyle(p).overflow==='hidden'&&!e.closest('.hbar,.bars,svg')){
            var pr=p.getBoundingClientRect();
            if(b.bottom>pr.bottom+2||b.right>pr.right+2||b.left<pr.left-2)over.push('cut '+tag+' in '+p.className+' '+(e.textContent||'').trim().slice(0,30));
          }
        });
        out.push({n:i+1,id:s.id,steps:steps[i],fill:Math.round(maxB/720*100),over:over.slice(0,8)});
      });
      var pre=document.createElement('pre');pre.id='chk';pre.textContent=JSON.stringify(out);
      document.body.appendChild(pre);
    };
    (document.fonts&&document.fonts.ready?document.fonts.ready:Promise.resolve()).then(function(){
      var all=document.fonts?[].slice.call(document.fonts).map(function(f){return f.load().catch(function(){});}):[];
      Promise.all(all).then(run);
    });
  }
})();
