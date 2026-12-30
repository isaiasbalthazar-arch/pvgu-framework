/* PVGU Studio 0.1 — conventional tensor diagnostics, not new physics. */
(function(g){'use strict';
 const dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0);
 const norm=a=>Math.sqrt(dot(a,a));
 // Frobenius-orthonormal STF spectrum; rotate about z in a common Cartesian basis.
 function tensor(A,phi,theta){
   if(![A,phi,theta].every(Number.isFinite)||A<0) throw Error('Invalid tensor parameters');
   const p=phi*Math.PI/180,t=theta*Math.PI/180,c=Math.cos(t),s=Math.sin(t);
   const [l,m,n]=[0,1,2].map(i=>A*Math.sqrt(2/3)*Math.cos(p+i*2*Math.PI/3));
   const xy=(l-m)*c*s;
   return [l*c*c+m*s*s,xy,0,xy,l*s*s+m*c*c,0,0,0,n];
 }
 function memory(X,Y,w){
   if(!Array.isArray(X)||!Array.isArray(Y)||!Array.isArray(w)||!X.length||X.length!==Y.length||X.length!==w.length||![...X,...Y].every(a=>Array.isArray(a)&&a.length===9&&a.every(Number.isFinite))||!w.every(a=>Number.isFinite(a)&&a>=0)||w.every(a=>a===0))throw Error('Invalid paired sample');
   let xx=0,yy=0,xy=0,ab=0,ws=0;
   for(let i=0;i<X.length;i++){xx+=w[i]*dot(X[i],X[i]);yy+=w[i]*dot(Y[i],Y[i]);xy+=w[i]*dot(X[i],Y[i]);ab+=w[i]*norm(X[i])*norm(Y[i]);ws+=w[i];}
   const den=Math.sqrt(xx*yy),M=den>0?xy/den:null,amp=den>0?ab/den:null,form=ab>0?xy/ab:null;
   return {M,amp,form,Q1:1.5*xx/ws,Q2:1.5*yy/ws,error:M!==null&&form!==null?Math.abs(M-amp*form):null};
 }
 function demo(scale,spread,angle,shape){const base=[1,.75,1.35];const X=base.map((a,i)=>tensor(a,20+i*20,i*25));const Y=base.map((a,i)=>tensor(a*scale*(1+(i-1)*spread),20+i*20+shape,i*25+angle));return {X,Y,...memory(X,Y,[1,1,1])};}
 const allowed=['pt','en','es'];
 const https=s=>{try{const u=new URL(s);return u.protocol==='https:'&&!u.username&&!u.password;}catch{return false;}};
 function validateFeed(o){
   if(!o||o.schema!==1||o.publication!=='approved'||typeof o.date!=='string'||!/^\d{4}-\d{2}-\d{2}$/.test(o.date)||!Array.isArray(o.results)||o.results.length>100)throw Error('Invalid feed schema');
   const ids=new Set();for(const r of o.results){if(!r||typeof r.id!=='string'||!/^[-A-Za-z0-9_]{1,48}$/.test(r.id)||ids.has(r.id)||!https(r.source)||!['compatible','negative','inconclusive','pending','reserved'].includes(r.status)||!allowed.every(k=>typeof r.title?.[k]==='string'&&r.title[k].length>0&&r.title[k].length<=180&&typeof r.summary?.[k]==='string'&&r.summary[k].length<=1000))throw Error('Invalid result');ids.add(r.id);}
   return o;
 }
 function observables(z,v,r){
   if(![z,v,r].every(Number.isFinite)||z<0||z>30||v<=0||v>1||r<0||r>1)throw Error('Invalid observable parameters');
   const Om=.306,A=.09996,w=5.096,H0=69.194, y=1+z,E2=Om*y**3+1-Om,phase=w*Math.log(y),ratio=Math.exp(A*Math.sin(phase)),H=H0*Math.sqrt(E2);
   const q=-1+1.5*Om*y**3/E2+A*w*Math.cos(phase),conv=299792458*100*10*365.25*86400/3.0856775814913673e19;
   return {ratio,q,drift:conv*(H0-H*ratio/y),driftGR:conv*(H0-H/y),phi:1/(1+Math.exp(-1.35*(1/y-1/31))),neff:.5*r**4/v**3/((7/8)*(4/11)**(4/3)),extrapolated:z>2.26};
 }
 const api={observables,dot,norm,tensor,memory,demo,validateFeed,https};if(typeof module!=='undefined'&&module.exports)module.exports=api;else g.PVGU46Core=api;
})(typeof window!=='undefined'?window:globalThis);
