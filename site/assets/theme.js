
(function(){
  var KEY='ycz-theme';
  function get(){try{return localStorage.getItem(KEY)}catch(e){return null}}
  function set(t){try{localStorage.setItem(KEY,t)}catch(e){}}
  function apply(t){
    document.documentElement.setAttribute('data-theme',t);
    var b=document.getElementById('theme-toggle');
    if(b){b.textContent=t==='dark'?'亮色':'暗色';
          b.setAttribute('aria-pressed',t==='dark'?'true':'false');}
  }
  var saved=get();
  var mq=window.matchMedia&&window.matchMedia('(prefers-color-scheme: dark)');
  var initial=saved||((mq&&mq.matches)?'dark':'light');
  apply(initial);
  function init(){
    var b=document.getElementById('theme-toggle');
    if(!b)return;
    apply(document.documentElement.getAttribute('data-theme')||initial);
    b.addEventListener('click',function(){
      var cur=document.documentElement.getAttribute('data-theme')==='dark'?'light':'dark';
      set(cur); apply(cur);
    });
  }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',init);
  else init();
})();
