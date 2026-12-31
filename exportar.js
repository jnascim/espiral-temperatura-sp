(async()=>{const q=new URLSearchParams(location.search),th=q.get('th'),W=1080,H=1350,FPS=30,t=T[th],E=(+q.get('h')||H)/H;const cv=document.createElement('canvas');cv.width=Math.round(W*E);cv.height=Math.round(H*E);const c=cv.getContext('2d');c.scale(E,E);
const A=750,HOLD=150,only=q.get('f');
for(let f=only?+only:0;f<(only?+only+1:A+HOLD);f++){const p=11+(N-1-11)*Math.min(1,f/(A-1));c.fillStyle=t.bg;c.fillRect(0,0,W,H);
draw(c,{cx:W/2,cy:735,R:445,th,mode:'r12',p,hi:null});
c.textAlign='left';c.textBaseline='alphabetic';c.fillStyle=t.ink;c.font=`500 50px ${FONT}`;c.fillText('Temperatura em São Paulo, 1961–2026',56,96);
c.fillStyle=t.mut;c.font=`27px ${FONT}`;c.fillText('Desvio em relação à média de 1961–1990, em médias móveis de 12 meses',56,142);
c.font=`21px ${FONT}`;c.fillText('Fonte: INMET, Mirante de Santana (83781, completada com a A701). Dados até 30/12/2026.',56,1286);
c.fillText('Inclui o efeito da urbanização no entorno da estação.',56,1316);
const b=await new Promise(r=>cv.toBlob(r,'image/png'));await fetch(`/frame?th=${th}&f=${f}`,{method:'POST',body:b})}
await fetch(`/done?th=${th}`,{method:'POST'})})()
