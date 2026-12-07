/* small bar charts: <div class="bc" data-v="12,13,14" data-max="15" data-min="0" data-l="2023,2024,2025" data-h="150"> */
document.querySelectorAll('.bc').forEach(function(el){
  var v=el.dataset.v.split(',').map(Number),max=+el.dataset.max,min=+(el.dataset.min||0);
  var labs=(el.dataset.l||'').split(','),H=+(el.dataset.hgt||150),u=H/(max-min),base=-min*u;
  var pos=el.dataset.c||'#1b2d55',neg=el.dataset.cn||'#d93a45';
  var h='<div class="bc-a" style="height:'+H+'px">';
  v.forEach(function(x,i){
    var px=Math.abs(x)*u,left=(i*100/v.length+12/v.length*2)+'%',w=(100/v.length-24/v.length*2)+'%';
    var txt=x<0?'('+Math.abs(x)+')':String(x);
    if(x>=0)h+='<i class="bar" style="left:'+left+';width:'+w+';bottom:'+base+'px;--h:'+px+'px;background:'+pos+';border-radius:6px 6px 0 0"></i><b style="left:'+left+';width:'+w+';bottom:'+(base+px+2)+'px">'+txt+'</b>';
    else h+='<i class="bar" style="left:'+left+';width:'+w+';top:'+(H-base)+'px;--h:'+px+'px;background:'+neg+';border-radius:0 0 6px 6px"></i><b style="left:'+left+';width:'+w+';top:'+(H-base+px+1)+'px;color:'+neg+'">'+txt+'</b>';
  });
  h+='<s style="bottom:'+base+'px"></s></div><div class="bc-l">'+labs.map(function(l){return '<span>'+l+'</span>';}).join('')+'</div>';
  el.innerHTML=h;
});
