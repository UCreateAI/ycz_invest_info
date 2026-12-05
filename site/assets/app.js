
(function(){
  var q=document.getElementById('q'); if(!q) return;
  var box=document.getElementById('results');
  var data=window.__INDEX__||[];
  function esc(s){return s.replace(/</g,'&lt;');}
  function snippet(text,v){
    var i=text.toLowerCase().indexOf(v);
    if(i<0) return text.slice(0,70);
    var a=Math.max(0,i-30), b=Math.min(text.length,i+50);
    return (a>0?'…':'')+text.slice(a,b)+(b<text.length?'…':'');
  }
  function render(list,v){
    if(!v){box.innerHTML='';return;}
    if(!list.length){box.innerHTML='<div class="res" style="color:#9aa5b1">没有匹配结果</div>';return;}
    box.innerHTML=list.slice(0,40).map(function(d){
      return '<div class="res"><a href="'+d.u+'">'+esc(d.t)+'</a> '+
      '<span style="color:#9aa5b1;font-size:12px">'+esc(d.p)+'</span>'+
      '<div style="color:#6b7280;font-size:12.5px">'+esc(snippet(d.x,v))+'</div></div>';
    }).join('');
  }
  q.addEventListener('input',function(){
    var v=q.value.trim().toLowerCase();
    render(data.filter(function(d){
      return (d.t+' '+d.h+' '+d.x).toLowerCase().indexOf(v)>=0;
    }),v);
  });
})();
