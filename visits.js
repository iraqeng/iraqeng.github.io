// Visitor and PDF download counts (GoatCounter, no cookies). Set the account code to switch it on.
(()=>{
 const code='';
 if(!code)return;
 const s=document.createElement('script');s.async=true;s.src='https://gc.zgo.at/count.js';
 s.dataset.goatcounter=`https://${code}.goatcounter.com/count`;document.head.append(s);
 const count=e=>{
  const a=e.target.closest&&e.target.closest('a[href]');if(!a||!/\.pdf$/i.test(a.pathname)||(e.type==='auxclick'&&e.button!==1))return;
  const f=a.pathname.split('/').pop();
  if(window.goatcounter&&goatcounter.count)goatcounter.count({path:'download-'+f,title:'PDF: '+f,event:true});
 };
 addEventListener('click',count);addEventListener('auxclick',count);
})();
