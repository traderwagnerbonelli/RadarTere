'use strict';
((root)=>{
  const norm=x=>String(x??'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().trim();
  const id=p=>new URL(p.profile_url).pathname.split('/').filter(Boolean).pop();
  function person(d,wanted){
    if(!d)return null;
    const docs=d.dossiers.filter(r=>r.authors.some(a=>a.id===wanted));
    const reports=d.news_records.filter(r=>r.person?.id===wanted||(r.timeline??[]).some(e=>e.person?.id===wanted));
    const notes=d.news_notes.filter(r=>r.people.some(p=>p.id===wanted));
    const sessions=d.sessions.flatMap(s=>s.items.filter(i=>i.mentions.some(m=>m.id===wanted)).map(i=>({s,i,mentions:i.mentions.filter(m=>m.id===wanted)})));
    const mandates=d.mandate_events.filter(e=>e.person_ids.includes(wanted)||e.related_id===wanted);
    // Distinct identifiers only: never count timeline stages as independent proposals.
    const numbered=new Set([...docs,...reports].map(r=>r.id)).size;
    return {docs,reports,notes,sessions,mandates,numbered};
  }
  function history(p,wanted){
    if(!p)return [];
    const rows=[];
    for(const e of p.mandates)rows.push({date:e.date,title:e.title,detail:e.limit,source:e.source,type:'Mandato'});
    for(const d of p.docs)rows.push({date:d.session_date,title:d.id+' — '+d.title,detail:d.limit,source:d.pdf,type:'Minuta · autoria indicada'});
    for(const r of p.reports)for(const e of (r.timeline??[r])){
      if(e.person?.id!==wanted)continue;
      const role=e.role==='vereador'?'Autoria informada':e.role==='apresentador'?'Apresentação atribuída':'Vínculo informado';
      rows.push({date:e.date,title:r.id+' — '+r.title,detail:role+' · '+e.status,source:e.source,type:'Notícia institucional'});
    }
    for(const r of p.notes)rows.push({date:r.date,title:r.title,detail:r.people.filter(x=>x.id===wanted).map(x=>x.role).join(', ')+' · '+r.kind,source:r.source,type:'Referência sem número'});
    for(const {s,i,mentions} of p.sessions)rows.push({date:s.date,title:i.id+' — '+i.title,detail:'Manifestação noticiada, não autoria ou voto: '+mentions.map(m=>m.description).join('; '),source:s.news,type:'Sessão'});
    return rows.sort((a,b)=>b.date.localeCompare(a.date));
  }
  function district(d,q){
    const term=norm(q);if(!d||!term)return {docs:[],reports:[],notes:[]};
    return {docs:d.dossiers.filter(x=>x.localities.some(l=>norm(l.label).includes(term))),reports:d.news_records.filter(r=>r.localities.some(l=>norm(l).includes(term))),notes:d.news_notes.filter(r=>r.localities.some(l=>norm(l).includes(term)))};
  }
  // Editorial topics, reviewed against the cited record, not official classifications.
  const themes={
  "nota-2026-02-26-aguas": "Água e saneamento",
  "nota-2025-05-21-tereprev": "Gestão e fiscalização",
  "nota-2025-05-21-beiralinha": "Equipamentos comunitários",
  "nota-2026-10-06-emendas": "Gestão e fiscalização",
  "nota-2026-10-06-manilhas": "Água e saneamento",
  "nota-2026-10-06-bonsucesso": "Saúde",
  "nota-2026-10-06-caleme-posse": "Saúde e infraestrutura",
  "nota-2026-10-06-posse-saude": "Saúde",
  "nota-2026-10-06-vargem-grande": "Energia e iluminação",
  "nota-2026-10-06-posse-estrada": "Vias e trânsito",
  "nota-2026-10-06-recomecar-mulher": "Assistência e inclusão",
  "nota-2026-10-06-relacionamentos": "Assistência e inclusão",
  "nota-2025-03-06-agua-quente-requerimento": "Meio ambiente",
  "nota-2025-03-06-agua-quente-fiscalizacao": "Meio ambiente",
  "nota-2025-03-06-agua-quente-turismo": "Turismo e economia",
  "nota-2025-03-06-agua-quente-forca-tarefa": "Meio ambiente",
  "nota-2025-03-06-agua-quente-oficios": "Meio ambiente",
  "nota-2026-03-05-cruzeiro": "Vias e trânsito",
  "nota-2026-03-05-imbui-vargem": "Vias e trânsito",
  "nota-2026-03-05-canoas-prata-varginha": "Vias e trânsito",
  "nota-2026-03-05-meudon-cameras": "Segurança",
  "nota-2026-03-24-crefito-apoio": "Saúde",
  "nota-2026-03-03-cuidadores": "Educação",
  "nota-2026-03-03-fontes": "Água e saneamento",
  "nota-2026-03-03-praca-olimpica": "Segurança",
  "nota-2026-03-03-sao-pedro": "Saúde",
  "nota-2026-03-03-br495": "Vias e trânsito",
  "nota-2026-03-03-pavimento": "Vias e trânsito",
  "nota-2026-03-03-contrapartidas": "Água e saneamento",
  "nota-2026-04-28-endometriose": "Saúde",
  "nota-2026-04-28-minuto-silencio": "Homenagens",
  "PL-197-2025": "Turismo e economia",
  "PL-010-2026": "Gestão e fiscalização",
  "PL-017-2026": "Gestão e fiscalização",
  "PL-018-2026": "Gestão e fiscalização",
  "PL-022-2026": "Turismo e economia",
  "PLC-007-2026": "Urbanismo",
  "PL-074-2026": "Saúde",
  "PL-075-2026": "Saúde",
  "PL-076-2026": "Turismo e economia",
  "REQ-APOIO-001-2026": "Assistência e inclusão",
  "PLC-009-2024": "Educação",
  "PL-029-2026": "Meio ambiente",
  "PLC-018-2025": "Gestão e fiscalização"
};
  for(const suffix of ['erika','adevaldo','andreia'])themes['nota-2025-02-20-congratulacoes-'+suffix]='Parabéns e congratulações';
  Object.assign(themes,{"nota-2025-05-15-rj130":"Vias e trânsito","nota-2025-05-15-sala-laranja":"Assistência e inclusão","nota-2025-05-15-hipismo":"Esporte e lazer","nota-2025-05-15-feirarte":"Turismo e economia","nota-2025-05-15-maes-solo":"Assistência e inclusão","nota-2025-05-15-farmacia":"Saúde","nota-2025-05-15-instituto-iad":"Assistência e inclusão","nota-2025-05-15-dia-teatro":"Datas comemorativas","nota-2025-05-15-gremio":"Cultura e patrimônio","nota-2025-05-15-vivendas":"Infraestrutura e serviços","nota-2025-05-15-pimentel":"Água e saneamento","nota-2025-08-07-procuradoria":"Organização institucional","nota-2025-08-07-revisao-lei-organica":"Organização institucional"});
  const theme=id=>themes[id]??'Outros assuntos';
  function activityRows(p,wanted){
    if(!p)return [];
    const rows=new Map();
    function add(r){
      const previous=rows.get(r.key);
      if(previous){previous.links.push(...r.links);previous.detail+=' · '+r.detail;previous.localities=[...new Set([...previous.localities,...r.localities])];previous.people=[...new Set([...previous.people,...r.people])];return}
      rows.set(r.key,r);
    }
    for(const r of p.docs){
      add({key:'number:'+r.id,title:r.title,number:r.id,date:r.session_date,kind:'Projeto numerado',theme:theme(r.id),
        localities:r.localities.map(x=>x.label),people:r.authors.map(x=>x.name),detail:'Minuta vinculada ao projeto · '+r.limit,links:[{url:r.pdf,label:'Abrir minuta oficial'},{url:r.source,label:'Abrir notícia na Câmara'}]});
    }
    for(const r of p.reports){
      const events=(r.timeline??[r]).filter(e=>!wanted||e.person?.id===wanted);
      if(!events.length)continue;
      const selected=events.at(-1),roles=events.map(e=>e.date.split('-').reverse().join('/')+' — '+(e.person?e.person.name+' ('+(e.role==='vereador'?'autoria informada':'apresentação atribuída')+')':'Autoria '+e.role)+' · '+e.status);
      add({key:'number:'+r.id,title:r.title,number:r.id,date:selected.date,kind:/^PL(C)?-/.test(r.id)?'Projeto numerado':'Outra referência numerada',theme:theme(r.id),localities:r.localities,people:events.map(e=>e.person?.name).filter(Boolean),
        detail:roles.join('; ')+'. Notícia institucional; íntegra, voto nominal, sanção ou vigência não comprovados nesta amostra.',
        links:events.map(e=>({url:e.source,label:'Abrir notícia na Câmara · '+e.date.split('-').reverse().join('/')}))});
    }
    for(const r of p.notes){
      const people=r.people.filter(x=>!wanted||x.id===wanted);
      add({key:'note:'+r.id,title:r.title,number:null,date:r.date,kind:'Relato sem número',theme:theme(r.id),localities:r.localities,people:people.map(x=>x.name),detail:people.map(x=>x.name+' — '+x.role).join('; ')+' · '+r.kind,links:[{url:r.source,label:'Abrir notícia na Câmara'},...(r.followup_source?[{url:r.followup_source,label:'Abrir notícia da primeira votação'}]:[])]});
    }
    for(const {s,i,mentions} of p.sessions??[]){
      add({key:'session:'+s.date+':'+i.id,title:i.title,number:i.id,date:s.date,kind:'Manifestação em pauta',theme:theme(i.id),localities:[],people:mentions.map(m=>m.name),detail:'Autoria da matéria: '+i.author_type+'. '+mentions.map(m=>m.name+' — '+m.description).join('; ')+'. Não é autoria, frequência ou voto nominal.',links:[{url:s.agenda_pdf+'#page='+s.page,label:'Abrir pauta oficial'},{url:s.news,label:'Abrir notícia na Câmara'}]});
    }
    return [...rows.values()].sort((a,b)=>b.date.localeCompare(a.date)||a.title.localeCompare(b.title,'pt-BR'));
  }
  const evidenceFilter=(rows,topic='',kind='',q='')=>rows.filter(r=>(!topic||r.theme===topic)&&(!kind||r.kind===kind)&&norm([r.title,r.number,r.detail,...r.localities,...r.people].join(' ')).includes(norm(q)));
  const viewRows=(rows,scope)=>scope==='local'?rows.filter(r=>r.localities.length):scope==='projects'?rows.filter(r=>r.kind==='Projeto numerado'):rows;
  // Finalidade editorial, somente atos explicitamente identificados nas fontes revisadas.
  // Menções, sugestões, manifestações e pedidos verbais não entram nesta contagem.
  const categories=[
    {id:'improvement',label:'Melhorias nos bairros e serviços',description:'Indicações e requerimentos de melhorias e serviços públicos.'},
    {id:'oversight',label:'Fiscalização e cobranças',description:'Requerimentos de informação e fiscalização.'},
    {id:'honor',label:'Homenagens',description:'Congratulações, títulos, nomes e datas honoríficas.'},
    {id:'legislation',label:'Propostas de lei',description:'Projetos de lei e de lei complementar não honoríficos.'},
    {id:'other',label:'Outras proposições',description:'Apoio, repúdio, assuntos institucionais e demais matérias.'}
  ];
  const classified={
    'PL-197-2025':'legislation','PL-017-2026':'legislation','PL-018-2026':'legislation',
    'PL-022-2026':'legislation','PLC-007-2026':'legislation','PL-074-2026':'legislation',
    'PL-075-2026':'legislation','PL-029-2026':'legislation','REQ-APOIO-001-2026':'other',
    'nota-2026-03-03-cuidadores':'improvement',
    'nota-2026-02-26-aguas':'oversight','nota-2025-05-21-tereprev':'oversight',
    'nota-2026-10-06-emendas':'oversight','nota-2025-03-06-agua-quente-requerimento':'oversight',
    'nota-2026-10-06-recomecar-mulher':'legislation','nota-2026-10-06-relacionamentos':'legislation',
    'nota-2025-02-20-congratulacoes-erika':'honor','nota-2025-02-20-congratulacoes-adevaldo':'honor',
    'nota-2025-02-20-congratulacoes-andreia':'honor'
  };
  Object.assign(classified,{"nota-2025-05-15-rj130":"improvement","nota-2025-05-15-sala-laranja":"legislation","nota-2025-05-15-hipismo":"legislation","nota-2025-05-15-feirarte":"legislation","nota-2025-05-15-maes-solo":"legislation","nota-2025-05-15-farmacia":"legislation","nota-2025-05-15-instituto-iad":"legislation","nota-2025-05-15-dia-teatro":"honor","nota-2025-05-15-gremio":"legislation","nota-2025-08-07-procuradoria":"other","nota-2025-08-07-revisao-lei-organica":"other"});
  function classifiedRows(d,wanted){
    if(!d)return [];
    const subset={
      docs:d.dossiers.filter(r=>classified[r.id]&&(!wanted||r.authors.some(a=>a.id===wanted))),
      reports:d.news_records.filter(r=>classified[r.id]&&(r.timeline??[r]).some(e=>e.person&&(!wanted||e.person.id===wanted)&&['vereador','apresentador'].includes(e.role))),
      notes:d.news_notes.filter(r=>classified[r.id]&&(!wanted||r.people.some(p=>p.id===wanted)))
    };
    // When rendering the Câmara-wide aggregate, include only each unique item once.
    return activityRows(subset,wanted).flatMap(r=>{
      const key=r.key.slice(r.key.indexOf(':')+1),category=classified[key];
      if(!category)return [];
      const people=[...new Set(r.people)];
      return [{...r,people,category,kind:r.number?(r.kind==='Projeto numerado'?'Projeto numerado':'Proposição numerada'):'Ato noticiado sem número'}];
    });
  }
  const categoryRows=(rows,cat)=>rows.filter(r=>r.category===cat);
  const api={norm,id,person,history,district,activityRows,evidenceFilter,viewRows,categories,classifiedRows,categoryRows};
  if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.DashboardModel=api;
})(globalThis);
