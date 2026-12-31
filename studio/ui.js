(function(){'use strict';
 const root=document.getElementById('pvgu46'); if(!root||root.dataset.ready)return;root.dataset.ready='1';
 const C=window.PVGU46Core,T=/*TRANSLATIONS*/,local=/*RECORDS*/;
 const $=id=>root.querySelector('#pvgu46-'+id), langcodes=['pt','en','es'];
 let lang='pt',records=local,feedKey='disconnected',feedDate='',last=null,serial=0;
 const t=k=>T[k]?.[langcodes.indexOf(lang)]||k;
 const params={scale:1.2,spread:.3,angle:30,shape:20};
 const fmt=x=>x===null?'—':x===undefined?'—':Math.abs(x)<1e-10&&x!==0?x.toExponential(2):x.toLocaleString(lang==='pt'?'pt-BR':lang==='es'?'es-ES':'en-US',{minimumFractionDigits:4,maximumFractionDigits:4});
 function calc(){const values=Object.keys(params).map(k=>{const v=Number($(k).value);$(k+'-out').textContent=v.toLocaleString(lang==='pt'?'pt-BR':lang==='es'?'es-ES':'en-US',{maximumFractionDigits:2});return v;});last=C.demo(...values);for(const k of ['M','amp','form','Q1','Q2','error'])$(k).textContent=fmt(last[k]);$('rot').setAttribute('transform',`translate(240 72) rotate(${values[2]})`);return values;}
 const el=(tag,txt,cls)=>{const x=document.createElement(tag);x.textContent=txt;if(cls)x.className=cls;return x;};
 function render(){const target=$('tracker');target.replaceChildren();const sel=$('filter').value;const list=records.filter(r=>sel==='all'||r.status===sel);if(!list.length)target.append(el('p',t('empty')));for(const r of list){const row=el('article','','entry');row.append(el('small',r.id,'muted'),el('h3',r.title[lang]),el('span',t(r.status),'status'),el('p',r.summary[lang]));const a=el('a',t('source_link'));a.href=r.source;a.target='_blank';a.rel='noopener noreferrer';row.append(a);target.append(row);}}
 function status(){ $('feedstatus').textContent=t(feedKey)+(feedDate?' · '+feedDate:''); }
 function obs(){const z=Number($('z').value),v=Number($('vb').value),r=Number($('tratio').value),o=C.observables(z,v,r);for(const [k,x] of [['z-out',z],['vb-out',v],['tratio-out',r],['h-ratio',o.ratio],['q-val',o.q],['phi-val',o.phi],['neff',o.neff]])$(k).textContent=fmt(x);$('drift').textContent=fmt(o.drift)+' / '+fmt(o.driftGR);$('domain').textContent=t(o.extrapolated?'domainextra':'domainhist');}
 for(const k of ['z','vb','tratio'])$(k).addEventListener('input',obs);
 function setLang(l){lang=l;root.lang=l==='pt'?'pt-BR':l;root.querySelectorAll('[data-t]').forEach(x=>x.textContent=t(x.dataset.t));root.querySelectorAll('[data-lang]').forEach(x=>x.setAttribute('aria-pressed',String(x.dataset.lang===l)));calc();obs();render();status();}
 root.querySelectorAll('[data-lang]').forEach(x=>x.addEventListener('click',()=>setLang(x.dataset.lang)));
 Object.keys(params).forEach(k=>$(k).addEventListener('input',calc));$('reset').addEventListener('click',()=>{for(const k in params)$(k).value=params[k];calc();});$('filter').addEventListener('change',render);
 $('download').addEventListener('click',()=>{const values=calc();const out={schema:1,version:'0.2.1',kind:'synthetic_demo',parameters:Object.fromEntries(Object.keys(params).map((k,i)=>[k,values[i]])),weights:[1,1,1],basis:'common Cartesian',results:last};const url=URL.createObjectURL(new Blob([JSON.stringify(out,null,2)],{type:'application/json'}));const a=document.createElement('a');a.href=url;a.download='pvgu_tensor_demo.json';document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),1000);});
 async function refresh(){const n=++serial,u=$('url').value.trim();if(!C.https(u)){feedKey='badurl';status();return;}feedKey='fetching';status();const ctl=new AbortController(),timer=setTimeout(()=>ctl.abort(),12000);try{const res=await fetch(u,{credentials:'omit',referrerPolicy:'no-referrer',cache:'no-store',signal:ctl.signal});if(!res.ok)throw Error('HTTP');const reader=res.body.getReader();let size=0,parts=[];for(;;){const {done,value}=await reader.read();if(done)break;size+=value.length;if(size>512000){await reader.cancel();throw Error('size');}parts.push(value);}const all=new Uint8Array(size);let off=0;for(const x of parts){all.set(x,off);off+=x.length;}const data=C.validateFeed(JSON.parse(new TextDecoder().decode(all)));if(n!==serial)return;records=data.results;feedDate=data.date;feedKey='loaded';$('filter').value='all';render();}catch(e){if(n!==serial)return;feedKey='failed';}finally{clearTimeout(timer);if(n===serial)status();}}
 $('fetch').addEventListener('click',refresh);$('local').addEventListener('click',()=>{serial++;records=local;feedDate='';feedKey='disconnected';$('filter').value='all';render();status();});
 // Set only a reviewed public HTTPS feed URL here when a publishing service exists.
 const PUBLIC_FEED_URL='';
 setLang('pt');if(PUBLIC_FEED_URL&&C.https(PUBLIC_FEED_URL)){$('url').value=PUBLIC_FEED_URL;refresh();}
})();
