// Visitor and PDF download counts (GoatCounter, no cookies).
(()=>{
 const code='albayati';
 if(!code)return;
 const s=document.createElement('script');s.async=true;s.src='https://gc.zgo.at/count.js';
 s.dataset.goatcounter=`https://${code}.goatcounter.com/count`;document.head.append(s);
 const count=e=>{
  const a=e.target.closest&&e.target.closest('a[href]');if(!a||!/\.pdf$/i.test(a.pathname)||(e.type==='auxclick'&&e.button!==1))return;
  const f=a.pathname.split('/').pop();
  if(window.goatcounter&&goatcounter.count)goatcounter.count({path:'download-'+f,title:'PDF: '+f,event:true});
 };
 // Public counts. They appear once "Allow adding visitor counts on your website" is on in GoatCounter.
 const total=async p=>{try{const r=await fetch(`https://${code}.goatcounter.com/counter/${encodeURIComponent(p)}.json`);return r.ok?(await r.json()).count:''}catch{return ''}};
 const show=(where,cls,n,word)=>{if(!n||!where)return;const s=document.createElement('span');s.className=cls;s.textContent=n+' '+word+(n==='1'?'':'s');where.append(s)};
 total('TOTAL').then(n=>show(document.querySelector('.footlinks .profiles')||document.querySelector('.footlinks'),'visits',n,'visit'));
 const pdf=document.querySelector('.article a[href$=".pdf"]');
 if(pdf)total('download-'+pdf.pathname.split('/').pop()).then(n=>show(pdf.parentNode,'downloads',n,'download'));
 addEventListener('click',count);addEventListener('auxclick',count);
})();
