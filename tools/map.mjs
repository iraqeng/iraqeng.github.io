// Rebuilds the collaboration map in index.html from tools/collaborators.txt
// npm i --prefix /tmp/map d3-geo topojson-client topojson-simplify world-atlas@2 ; node tools/map.mjs /tmp/map/node_modules
import fs from 'fs';import path from 'path';import {createRequire} from 'module';
const mods=path.resolve(process.argv[2]),req=createRequire(mods+'/x.js');
const {geoNaturalEarth1,geoPath}=await import(mods+'/d3-geo/dist/d3-geo.mjs');
const topo=req('topojson-client'),simp=req('topojson-simplify');
const root=new URL('..',import.meta.url).pathname,esc=s=>s.replace(/&/g,'&amp;').replace(/"/g,'&quot;');
const rows=fs.readFileSync(root+'tools/collaborators.txt','utf8').trim().split('\n').filter(l=>l[0]!=='#').map(l=>{const [n,city,c,la,lo,a,b]=l.split('|');return{n,city,c,la:+la,lo:+lo,a:+a,b:+b}});
const P=geoNaturalEarth1().scale(208).translate([560,318]).precision(.4),g=geoPath(P);
let t=JSON.parse(fs.readFileSync(mods+'/world-atlas/land-50m.json'));
t=simp.simplify(simp.presimplify(t),.09);t=simp.filter(t,simp.filterWeight(t,.35));
const f=topo.feature(t,t.objects.land),polys=(f.features||[f]).flatMap(x=>x.geometry.type==='MultiPolygon'?x.geometry.coordinates:[x.geometry.coordinates]).filter(p=>p[0].some(q=>q[1]>-58));
const r1=s=>s.replace(/-?\d+\.\d+/g,n=>String(+(+n).toFixed(1)));
const land=r1(g({type:'MultiPolygon',coordinates:polys}));
const home=[-83.25,42.47],spots=new Map();
rows.forEach(r=>{const k=r.la+','+r.lo;if(!spots.has(k))spots.set(k,{...r,list:[]});spots.get(k).list.push(r)});
const [hx,hy]=P(home);let arcs='',dots='';
const curve=(x,y)=>{const d=Math.hypot(x-hx,y-hy);return r1(`M${hx},${hy}Q${(hx+x)/2},${(hy+y)/2-d*.2} ${x},${y}`)};
const say=r=>{const x=[];if(r.a)x.push(r.a+(r.a>1?' construction papers':' construction paper'));if(r.b)x.push(r.b+(r.b>1?' cross-cultural studies':' cross-cultural study'));return x.join(', ')};
[...spots.values()].sort((x,y)=>x.list.some(r=>r.a)-y.list.some(r=>r.a)).forEach(s=>{
 const kind=s.list.some(r=>r.a)?'c':'x',n=s.list.reduce((v,r)=>v+r.a+r.b,0),[x,y]=P([s.lo,s.la]),r=(3+Math.sqrt(n)*1.05).toFixed(1);
 arcs+=`<path class="${kind}" d="${curve(x,y)}"/>`;
 dots+=`<circle class="${kind}" cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="${r}" data-r="${r}" data-place="${esc(s.city+(s.city===s.c?'':', '+s.c))}" data-who="${esc(s.list.map(q=>q.n+': '+say(q)).join('|'))}"/>`});
const by={};rows.forEach(r=>(by[r.c]??=[]).push(r));
const names=Object.keys(by).sort((a,b)=>by[b].length-by[a].length||a.localeCompare(b));
const con=rows.filter(r=>r.a),nc=new Set(con.map(r=>r.c)).size;
const list=names.map(c=>`<li><b>${c}</b> ${by[c].map(r=>esc(r.n)).sort().join('; ')}</li>`).join('');
const html=`<!--map--><section id="collaboration" class="wrap section"><h2>Research collaboration</h2><p class="mapIntro">Dr. Al-Bayati has published with co-authors at <strong>${rows.length} institutions</strong> in <strong>${names.length} countries and regions</strong>. His construction papers alone link ${con.length} institutions across ${nc} of them.</p>
<figure class="map"><div class="mapTop"><ul><li class="c">Construction safety and engineering</li><li class="x">Cross-cultural studies only</li></ul><div class="views" role="group" aria-label="Map area" hidden><button type="button" data-view="0 15 1120 510" aria-pressed="true">World</button><button type="button" data-view="190 138 185 84.2" aria-pressed="false">United States</button><button type="button" data-view="512 103 296 134.8" aria-pressed="false">Europe and Middle East</button></div></div>
<svg viewBox="0 15 1120 510" role="img" aria-label="World map linking Lawrence Technological University to co-authors at ${rows.length} institutions. The full list follows the map."><path class="land" d="${land}"/><g class="arcs">${arcs}</g><g class="dots">${dots}<circle class="home" cx="${hx.toFixed(1)}" cy="${hy.toFixed(1)}" r="6" data-r="6" data-place="Southfield, Michigan" data-who="Lawrence Technological University"/></g></svg>
<div class="tip" hidden></div></figure>
<details class="mapList"><summary>See all ${rows.length} institutions</summary><ul>${list}</ul></details>
<p class="mapNote">Based on the papers listed above and OpenAlex records, December 2026. Co-authors are shown at the institution named on the paper.</p></section><!--/map-->
`;
let h=fs.readFileSync(root+'index.html','utf8').replace(/<!--map-->[\s\S]*?<!--\/map-->\n/,'');
h=h.replace('<section class="sub section" id="projects">',html+'<section class="sub section" id="projects">');
fs.writeFileSync(root+'index.html',h);
console.log(rows.length,'institutions',names.length,'countries; construction',con.length,nc,'; land',land.length,'section',html.length);
