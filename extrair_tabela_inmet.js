// Agrega por dia a tabela de https://tempo.inmet.gov.br/TabelaEstacoes/A701 (para meses ainda fora do ZIP anual).
// Uso: escolha o período e gere a tabela na página; cole este código no console do navegador.
// Comece o período um dia antes do desejado: o primeiro dia sai incompleto (n < 24).
{const f=s=>s?parseFloat(s.replace(',','.')):null;const D={};
for(const r of document.querySelectorAll('table tbody tr')){const c=[...r.cells].map(c=>c.innerText.trim());if(!/^\d\d\/\d\d\/\d{4}$/.test(c[0]))continue;
 const [d,m,y]=c[0].split('/').map(Number),h=+c[1].slice(0,2);const k=new Date(Date.UTC(y,m-1,d,h)-3600e3).toISOString().slice(0,10);
 const o=D[k]??={x:[],n:[]};if(c[3])o.x.push(f(c[3]));if(c[4])o.n.push(f(c[4]));if(h==12)o.t12=f(c[2]);if(h==0)o.t24=f(c[2]);}
console.log('data,n,tmax,tmin,t12utc,t24utc\n'+Object.entries(D).filter(([,o])=>o.x.length).map(([k,o])=>[k,o.x.length,Math.max(...o.x),Math.min(...o.n),o.t12,o.t24].join(',')).join('\n'))}
