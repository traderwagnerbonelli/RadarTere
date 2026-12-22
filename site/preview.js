'use strict';
(() => {
  const get=id=>document.getElementById(id);
  const norm=x=>String(x??'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().trim();
  const fmt=x=>Number(x).toLocaleString('pt-BR');
  const date=x=>String(x).split('-').reverse().join('/');
  const allowed=new Set(['camarateresopolis.com.br','dados.teresopolis.rj.gov.br','contabilidadeteresopolis.oppcloud.com.br','github.com','dados.tcerj.tc.br','dadosabertos.tse.jus.br','cdn.tse.jus.br']);
  function el(parent,tag,text,cls){const e=document.createElement(tag);if(text!==null&&text!==undefined)e.textContent=text;if(cls)e.className=cls;parent.append(e);return e}
  function link(parent,href,label,internal=false){
    const u=new URL(href,location.href);
    if(internal?u.origin!==location.origin:u.protocol!=='https:'||!allowed.has(u.hostname))return;
    const a=el(parent,'a',label);a.href=u.href;return a;
  }
  function navPerson(parent,p){return link(parent,'ficha.html?id='+encodeURIComponent(p.id),p.name,true)}
  const data=()=>fetch('data/preview-evidence.json?v=20',{cache:'no-store'}).then(r=>{if(!r.ok)throw Error('Dados indisponíveis');return r.json()});
  function dossier(parent,d){
    const a=el(parent,'article',null,'card');
    el(a,'span',d.type,'eyebrow');el(a,'h2',d.id+' — '+d.title);
    el(a,'p','Sessão noticiada: '+date(d.session_date));
    const authors=el(a,'p','Autores indicados: '); d.authors.forEach((p,i)=>{if(i)authors.append(document.createTextNode(' e '));navPerson(authors,p)});
    el(a,'h3','Localidades abrangidas pela minuta');
    const places=el(a,'div',null,'labels');
    for(const loc of d.localities)el(places,'span',loc.label,'label'+(loc.postal_match?'':' pending'));
    el(a,'p',d.limit,'notice');
    const links=el(a,'div',null,'source-links');link(links,d.source,'Notícia oficial');link(links,d.pdf,'Minuta em PDF');link(links,d.run,'Execução de auditoria');
    const details=el(a,'details');el(details,'summary','Rastreabilidade do documento');el(details,'p','Páginas: título '+d.pages.title+'; autores '+d.pages.authors+'; localidades '+d.pages.localities+'.');el(details,'p','SHA-256: '+d.sha256,'hash');
    return a;
  }
  function sessionCard(parent,s,items){
    const a=el(parent,'article',null,'card');
    el(a,'h3',s.kind+' · '+date(s.date));
    el(a,'p','Pauta publicada em '+date(s.agenda_published)+' · DOE '+s.edition+', página '+s.page);
    for(const item of items){
      const box=el(a,'section',null,'timeline');
      el(box,'h3',item.id+' — '+item.title);
      el(box,'p','Autoria institucional: '+item.author_type);
      el(box,'p',item.outcome);
      for(const e of item.followups||[]){const line=el(box,'p',date(e.date)+' · '+e.status+' · ');link(line,e.source,'Notícia oficial da Câmara')}
      for(const m of item.mentions){
        const p=el(box,'p','Manifestação noticiada: ');navPerson(p,m);p.append(document.createTextNode(' — '+m.description));
      }
    }
    el(a,'p',s.limit,'notice');
    const links=el(a,'div',null,'source-links');link(links,s.agenda_pdf+'#page='+s.page,'Pauta no Diário Oficial');link(links,s.news,'Notícia após a sessão');link(links,s.convocation_news,'Notícia da convocação');link(links,s.run,'Execução de triagem');
    const details=el(a,'details');el(details,'summary','Hash da pauta');el(details,'p','SHA-256: '+s.agenda_sha256,'hash');
    return a;
  }
  function newsCard(parent,r){
    const a=el(parent,'article',null,'card');
    el(a,'span','Notícia institucional','eyebrow');el(a,'h3',r.id+' — '+r.title);
    const role={executivo:'Autoria informada: Poder Executivo',vereador:'Autoria informada na notícia: ',apresentador:'Apresentação atribuída na notícia: ','não informado':'Autoria não identificada na notícia'};
    if(r.localities.length)el(a,'p','Localidade citada: '+r.localities.join(', '));
    el(a,'h4','Histórico de referências');
    const timeline=r.timeline??[r];
    for(const event of timeline){
      const box=el(a,'section',null,'timeline');
      el(box,'strong',date(event.date)+' · '+event.status);
      const p=el(box,'p',role[event.role]);if(event.person)navPerson(p,event.person);
      link(box,event.source,'Notícia oficial da Câmara');
    }
    el(a,'p','Relato institucional, sem íntegra, ata nominal ou comprovação de sanção/vigência nesta amostra. Etapas não são proposições distintas.','muted');
    return a;
  }
  function noteCard(parent,r){
    const a=el(parent,'article',null,'card');el(a,'span','Notícia institucional · '+date(r.date),'eyebrow');el(a,'h3',r.title);el(a,'p',r.kind);
    for(const person of r.people){const q=el(a,'p',person.role+': ');navPerson(q,person)}
    if(r.localities.length)el(a,'p','Localidade citada: '+r.localities.join(', '));
    el(a,'p','Referência sem número oficial nesta fonte; não é contabilizada como pedido formal distinto.','muted');link(a,r.source,'Notícia oficial da Câmara');if(r.followup_source){const row=el(a,'p');link(row,r.followup_source,'Notícia oficial da primeira votação')};return a;
  }
  function home(d){
    get('home-doe').textContent=fmt(d.gazette.years.reduce((n,y)=>n+y.entries,0));
    get('home-months').textContent=fmt(d.payroll.years.reduce((n,y)=>n+y.months.length,0));
    get('home-geo').textContent=fmt(d.geo.labels.length);
    get('home-status').textContent='Evidências consultadas em '+date(d.checked)+'.';
  }
  function docs(d){
    const q=get('doc-search'),results=get('doc-results');
    function render(){
      results.replaceChildren();
      const rows=d.dossiers.filter(r=>norm([r.title,r.id,...r.authors.map(x=>x.name),...r.localities.map(x=>x.label)].join(' ')).includes(norm(q.value)));
      get('doc-status').textContent=rows.length?rows.length+' dossiê(s) nesta amostra.':'Nenhum dossiê correspondente nesta amostra; cobertura incompleta.';
      rows.forEach(x=>dossier(results,x));
      const out=get('session-results');out.replaceChildren();
      let count=0;
      for(const s of d.sessions){
        const items=s.items.filter(i=>norm([i.id,i.title,i.author_type,...i.mentions.map(m=>m.name),s.date,date(s.date)].join(' ')).includes(norm(q.value)));
        count+=items.length;if(items.length)sessionCard(out,s,items);
      }
      get('session-status').textContent=count+' proposição(ões) de pauta nesta amostra; não é total de produtividade.';
      const news=get('news-results');news.replaceChildren();
      const reports=d.news_records.filter(r=>norm([r.id,r.title,r.person?.name,r.role,r.date,date(r.date),...r.localities,...(r.timeline??[]).flatMap(e=>[e.status,e.date,date(e.date),e.person?.name])].join(' ')).includes(norm(q.value)));
      get('news-status').textContent=reports.length+' identificação(ões) numerada(s) em notícias, com '+reports.reduce((n,r)=>n+(r.timeline?.length??1),0)+' etapa(s) relatada(s); não é total de proposições.';
      reports.forEach(r=>newsCard(news,r));
      const notes=get('note-results');notes.replaceChildren();
      const found=d.news_notes.filter(r=>norm([r.title,r.kind,r.date,date(r.date),...r.people.map(p=>p.name),...r.localities].join(' ')).includes(norm(q.value)));
      get('note-status').textContent=found.length+' referência(s) sem número nesta amostra.';found.forEach(r=>noteCard(notes,r));
    }
    q.addEventListener('input',render);render();
  }
  function geo(d){
    const q=get('geo-search'),labels=get('geo-labels'),results=get('geo-dossiers');
    function render(){
      labels.replaceChildren();results.replaceChildren();
      const rows=d.geo.labels.filter(x=>norm(x).includes(norm(q.value)));
      get('geo-status').textContent=fmt(rows.length)+' rótulos exibidos de '+fmt(d.geo.labels.length)+' rótulos postais ('+fmt(d.geo.rows)+' linhas no CSV; '+fmt(d.geo.blank)+' sem bairro).';
      rows.forEach(x=>el(labels,'span',x,'label'));
      const local=d.dossiers.flatMap(x=>x.localities.filter(l=>norm(l.label).includes(norm(q.value))).map(l=>({dossier:x,loc:l})));
      get('geo-dossier-status').textContent=local.length?local.length+' referência(s) de abrangência territorial na amostra.':'Nenhuma referência territorial nesta amostra. Não implica ausência de pedido.';
      const news=get('geo-news');news.replaceChildren();
      const reports=d.news_records.filter(r=>r.localities.some(l=>norm(l).includes(norm(q.value))));
      get('geo-news-status').textContent=reports.length+' referência(s) em notícias institucionais, não pedidos de obras.';
      reports.forEach(r=>newsCard(news,r));
      const notes=d.news_notes.filter(r=>r.localities.some(l=>norm(l).includes(norm(q.value))));
      get('geo-news-status').textContent=reports.length+' referência(s) numerada(s) e '+notes.length+' sem número em notícias; não é total de pedidos.';notes.forEach(r=>noteCard(news,r));
      for(const x of local){
        const a=el(results,'article',null,'card');el(a,'h3',x.loc.label);el(a,'p',x.dossier.id+' — '+x.dossier.title+' · '+x.loc.group);
        el(a,'p',x.loc.postal_match?'Rótulo conciliado exatamente com cadastro postal após normalização.':'Rótulo não conciliado exatamente com cadastro postal; não inferimos equivalência.','muted');
        const l=el(a,'div',null,'source-links');link(l,x.dossier.pdf,'Minuta oficial');link(l,'propostas.html','Ver dossiê',true);
      }
    }
    const s=get('geo-source');link(s,d.geo.source,'Cadastro oficial de logradouros – Prefeitura (2026)');
    el(s,'span',' · Atribuição: Secretaria Municipal de Ciência e Tecnologia.');
    q.addEventListener('input',render);render();
  }
  function finance(d){
    const b=d.annual_budget,box=get('annual-budget');
    const money=c=>new Intl.NumberFormat('pt-BR',{style:'currency',currency:'BRL'}).format(c/100);
    const grid=el(box,'div',null,'grid');
    for(const [label,value,desc] of [['Despesas pagas',b.paid_cents,'Total pago pela Câmara em 2025, conforme Anexo 12.'],['Despesas empenhadas',b.committed_cents,'Compromissos orçamentários; não equivalem ao total pago.'],['Pessoal e encargos pagos',b.personnel_and_charges_paid_cents,'Inclui pessoal e encargos de toda a Câmara, não apenas vereadores.']]){
      const card=el(grid,'section',null,'card');el(card,'h3',label);el(card,'div',money(value),'metric');el(card,'p',desc);
    }
    el(box,'p','Dotação atualizada: '+money(b.authorized_cents)+' · Despesa liquidada: '+money(b.liquidated_cents)+' · Saldo da dotação: '+money(b.remaining_authorization_cents)+'.');
    el(box,'p',b.scope,'notice');
    for(const s of b.sources){const p=el(box,'p');link(p,s.url+'#page='+s.page,s.title+' · página '+s.page);const detail=el(box,'details');el(detail,'summary','Hash do PDF');el(detail,'p','SHA-256: '+s.sha256,'hash')}
    link(box,b.hash_run,'Execução de verificação dos arquivos');
    el(box,'p','Conferência documental em '+date(b.checked)+'. Valores históricos do balanço; não são uma auditoria de legalidade.','muted');
    const years=d.payroll.years;
    const n=years.reduce((a,y)=>a+y.months.length,0),rows=years.reduce((a,y)=>a+y.rows,0);
    const max=years.at(-1);
    get('fin-months').textContent=fmt(n);get('fin-rows').textContent=fmt(rows);
    get('fin-last').textContent=String(max.months.at(-1)).padStart(2,'0')+'/'+max.year;
    const cal=get('fin-calendar'),names=['Jan','Fev','Mar','Abr','Mai','Jun','Jul','Ago','Set','Out','Nov','Dez'];
    for(const y of years){
      const a=el(cal,'section',null,'calendar-year');el(a,'h3',y.year+' · '+y.months.length+' de 12 competências');const months=el(a,'div',null,'months');
      names.forEach((name,i)=>{const yes=y.months.includes(i+1);const m=el(months,'span',name+(yes?' ✓':''),'month'+(yes?' found':''));m.setAttribute('aria-label',name+' '+y.year+': '+(yes?'referência localizada':'não identificada'));m.title=yes?'Referência localizada':'Referência não identificada';});
      el(a,'p',fmt(y.rows)+' registros pessoa-competência · Identidade: '+y.identity_status);
      link(a,y.evidence,'Execução de auditoria');
      const details=el(a,'details');el(details,'summary','Hash do CSV');el(details,'p','SHA-256: '+y.sha256,'hash');
    }
    const audit=d.tce_payroll, tce=get('fin-tce');
    if(audit&&tce){
      const statusLabels={coincidencia_numerica:'Coincidência numérica',divergencia_numerica:'Divergência numérica',somente_tce:'Apenas TCE-RJ',somente_csv:'Apenas CSV da Câmara'};
      const all=audit.years.flatMap(y=>y.months);
      const summary=el(tce,'div',null,'grid');
      for(const [key,label] of Object.entries(statusLabels)){const a=el(summary,'article',null,'card');el(a,'div',fmt(all.filter(r=>r.status===key).length),'metric');el(a,'h3',label)}
      for(const y of audit.years){
        const a=el(tce,'section',null,'calendar-year');el(a,'h3',String(y.year));
        const list=el(a,'ul');
        for(let m=1;m<=12;m++){
          const key=y.year+'-'+String(m).padStart(2,'0'),r=y.months.find(r=>r.competence===key);
          el(list,'li',names[m-1]+' — '+(r?statusLabels[r.status]:'Não localizada nas duas fontes'));
        }
        link(a,y.source,'Consultar agregados da API oficial · '+y.year);
        const detail=el(a,'details');el(detail,'summary','Hash da resposta');el(detail,'p','SHA-256: '+y.sha256,'hash');
      }
      el(tce,'p',audit.scope,'notice');link(tce,audit.documentation,'Documentação da API do TCE-RJ');el(tce,'span',' · ');link(tce,audit.run,'Execução da referência TCE');el(tce,'span',' · ');link(tce,audit.crosscheck_run,'Conferência recém-coletada');
    }
    get('fin-status').textContent='Atualização da evidência: '+date(d.checked)+'. O calendário não cobre exercícios futuros.';
  }
  function transpar(d){
    const b=get('doe-summary');for(const y of d.gazette.years){const p=el(b,'p');el(p,'strong',fmt(y.entries)+' entradas — '+y.year+' · ');link(p,y.source,'Consultar índice anual')}
    link(b,d.gazette.run,'Execução de inventário');
  }
  window.RadarPreview={data,el,link,date,dossier,norm,navPerson,sessionCard,newsCard,noteCard};
  const target=[['home-doe',home],['doc-results',docs],['geo-labels',geo],['fin-calendar',finance],['doe-summary',transpar]].find(([id])=>get(id));
  if(target)data().then(target[1]).catch(()=>{const selected=['home-status','doc-status','geo-status','fin-status','doe-summary'].find(id=>get(id));if(selected)get(selected).textContent='Evidência temporariamente indisponível. Consulte os documentos oficiais.'});
})();
