'use strict';
(() => {
  const el=id=>document.getElementById(id);
  const create=(tag,text)=>{const n=document.createElement(tag);n.textContent=text;return n};
  const safe=url=>{
    const u=new URL(url);
    if(u.protocol!=='https:'||!['camarateresopolis.com.br','www.camarateresopolis.com.br'].includes(u.hostname)||u.username||u.password||u.port)throw Error('Origem inválida');
    return u.href;
  };
  const date=s=>s.split('-').reverse().join('/');
  const limit=20;
  const inputs=['year','month','kind','edition'].map(x=>el('doe-'+x));
  let page=0,entries=[],coverage={};
  function rows(){
    const [year,month,kind,num]=inputs.map(e=>e.value.trim());
    return entries.filter(e=>(!year||e.date.slice(0,4)===year)&&(!month||e.date.slice(5,7)===month)&&(!kind||e.kind===kind)&&(!num||(/^\d+$/.test(num)&&e.edition===Number(num))));
  }
  function render(){
    const matching=rows(),pages=Math.ceil(matching.length/limit);
    page=Math.min(page,Math.max(0,pages-1));
    const results=el('doe-results');results.replaceChildren();
    for(const e of matching.slice(page*limit,page*limit+limit)){
      const li=create('li',''),label=create('div','');
      label.append(create('strong','Edição '+e.edition+' — '+(e.kind==='regular'?'Regular':'Extraordinária')),create('span',date(e.date)));
      const a=create('a','Abrir PDF oficial');a.href=safe(e.url);a.setAttribute('aria-label','Abrir PDF oficial da edição '+e.edition+', '+e.kind+', '+date(e.date));
      const info=coverage[e.url];
      if(info){
        label.append(create('span',info.pages+' página(s) com texto extraído'));
        const details=create('details','');details.append(create('summary','Rastreabilidade do PDF'),create('p','SHA-256: '+info.sha256));details.lastChild.className='hash';label.append(details);
      }
      li.append(label,a);results.append(li);
    }
    el('doe-status').textContent=matching.length+' de '+entries.length+' entradas'+(matching.length?' no catálogo.':' — nenhuma correspondência. Isso não comprova ausência de publicação.');
    el('doe-page').textContent=pages?'Página '+(page+1)+' de '+pages:'';
    el('doe-prev').disabled=page===0;el('doe-next').disabled=page+1>=pages;
  }
  fetch('data/doe-catalog.json?v=13').then(r=>{if(!r.ok)throw Error('Catálogo indisponível');return r.json()}).then(d=>{
    entries=d.entries;
    if(/^https:\/\/github\.com\/traderwagnerbonelli\/RadarTere\/actions\/runs\/\d+$/.test(d.run))el('doe-run').href=d.run;
    for(const index of [...d.indexes].sort((a,b)=>b.year-a.year)){
      const option=create('option',String(index.year));option.value=String(index.year);inputs[0].append(option);
      const li=create('li',''),a=create('a',index.year+' — '+index.count+' entradas');a.href=safe(index.url);
      const detail=create('details','');detail.append(create('summary','Hash do índice'),create('p',index.sha256));detail.lastChild.className='hash';li.append(a,detail);el('doe-sources').append(li);
    }
    el('doe-retrieved').textContent='Inventário coletado em '+date(d.retrieved_at.slice(0,10))+'.';
    inputs.forEach(e=>e.addEventListener('input',()=>{page=0;render()}));
    el('doe-prev').addEventListener('click',()=>{page--;render()});
    el('doe-next').addEventListener('click',()=>{page++;render()});
    render();
    fetch('data/doe-triage-coverage.json?v=13').then(r=>{if(!r.ok)throw Error();return r.json()}).then(a=>{
      if(a.documents!==entries.length||Object.keys(a.entries).length!==entries.length||!entries.every(e=>a.entries[e.url]))throw Error();
      coverage=a.entries;
      el('doe-triage').textContent=a.documents+' PDFs processados · '+a.pages+' páginas com texto · '+a.candidate_pages+' páginas sinalizadas pela busca textual. Não comprova integridade jurídica, completude de atos ou ausência de atividades.';
      for(const run of a.runs){const link=create('a','Triagem de '+date(run.start)+' a '+date(run.end));link.href=run.run;const li=create('li','');li.append(link);el('doe-triage-runs').append(li)}
      render();
    }).catch(()=>{el('doe-triage').textContent='Relatório de triagem temporariamente indisponível. O catálogo permanece acessível.'});
  }).catch(()=>{el('doe-status').textContent='Catálogo temporariamente indisponível. Consulte o índice oficial da Câmara.'});
})();
