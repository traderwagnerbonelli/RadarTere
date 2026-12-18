'use strict';
(async()=>{
  const get=id=>document.getElementById(id),api=window.RadarPreview,model=window.DashboardModel;
  const {el,link,date,dossier,newsCard,noteCard,sessionCard}=api;
  const dialog=get('detail-dialog'),body=get('detail-body'),title=get('detail-title');
  let opener,roster=null,d=null;
  const money=c=>new Intl.NumberFormat('pt-BR',{style:'currency',currency:'BRL'}).format(c/100);
  function internal(parent,url,label){return link(parent,url,label,true)}
  function official(parent,url,label){try{return link(parent,url,label)}catch{return null}}
  function open(t,render){opener=document.activeElement;title.textContent=t;body.replaceChildren();render(body);dialog.showModal();get('close-dialog').focus()}
  for(const name of ['close-dialog','close-bottom'])get(name).addEventListener('click',()=>dialog.close());
  dialog.addEventListener('close',()=>{if(opener?.isConnected)opener.focus()});
  function method(out){
    el(out,'p','O Radar Terê apresenta fatos rastreáveis. O cadastro institucional não comprova exercício contínuo. Não produzimos notas, rankings ou juízos de eficiência.');
    for(const [heading,desc] of [
      ['Atuação documentada','Identificações numeradas de proposições e minutas vinculadas à pessoa na evidência revisada. Cada identificação é contada uma vez. Relatos sem número e manifestações em sessão aparecem separadamente; não se somam como projetos ou pedidos.'],
      ['Presença e votação','Somente atas, listas de presença e votações nominais verificadas permitem publicar frequências e votos. Notícias e manifestações não substituem esses registros.'],
      ['Remuneração','Os valores individuais mensais e acumulados da legislatura ainda aguardam validação de identidade, exercício e natureza contábil. O balanço de 2025 refere-se à Câmara inteira.'],
      ['Histórico','Linha cronológica dos fatos documentados nesta amostra; não representa todas as atividades realizadas.']
    ]){const x=el(out,'section',null,'detail-group');el(x,'h3',heading);el(x,'p',desc)}
    internal(out,'transparencia.html','Consultar fontes, limites e cobertura');
  }
  get('method-button').addEventListener('click',()=>open('Como ler os cards?',method));
  function detail(p,kind){
    const wanted=model.id(p),v=model.person(d,wanted);
    const labels={activity:'Atuação documentada',attendance:'Presença em sessões',pay:'Remuneração',vote:'Votos nominais',history:'Histórico documentado'};
    open(p.name+' · '+labels[kind],out=>{
      if(kind==='attendance'||kind==='vote'){
        el(out,'p','Não validado','metric');
        el(out,'p',kind==='attendance'?'Não dispomos de listas de presença e de um total de sessões oficialmente conciliados para calcular a frequência. Um gráfico sem esses dados seria enganoso.':'Não dispomos de votos nominais auditados por proposição. Aprovação em notícia não identifica como cada vereador votou.','notice');
        internal(out,'transparencia.html','Consultar cobertura documental');
      }else if(kind==='pay'){
        el(out,'p','Não validado','metric');
        el(out,'p','O salário mensal e o acumulado individual ainda não foram liberados: é necessário validar o exercício do mandato, o vínculo de cada pessoa e a natureza dos valores. Não significa que não houve pagamento.','notice');
        if(d){const names=['Jan','Fev','Mar','Abr','Mai','Jun','Jul','Ago','Set','Out','Nov','Dez'];el(out,'h3','Cobertura da folha da Câmara (não individual)');
          for(const y of d.payroll.years){const box=el(out,'section',null,'calendar-year');el(box,'h3',y.year+' · '+y.months.length+' de 12 competências');const cal=el(box,'div',null,'months');names.forEach((n,i)=>{const yes=y.months.includes(i+1);const m=el(cal,'span',n+(yes?' ✓':''),'month'+(yes?' found':''));m.setAttribute('aria-label',n+': '+(yes?'referência localizada':'não localizada'))});official(box,y.evidence,'Execução de auditoria')}
        }
        internal(out,'financeiro.html','Consultar auditoria financeira e balanço');
      }else if(!v){el(out,'p','Evidências temporariamente indisponíveis; consulte as fontes oficiais.','notice')}
      else if(kind==='activity'){
        el(out,'p','Referências vinculadas nesta amostra — não equivalem à produtividade total. A autoria, a apresentação e a manifestação são distinguidas.','notice');
        el(out,'h3','Identificações numeradas: '+v.numbered);
        v.docs.forEach(r=>dossier(out,r));v.reports.forEach(r=>newsCard(out,r));
        if(!v.numbered)el(out,'p','Nenhuma identificação numerada localizada nesta amostra.');
        el(out,'h3','Referências sem número: '+v.notes.length);v.notes.forEach(r=>noteCard(out,r));
        if(!v.notes.length)el(out,'p','Nenhuma referência sem número localizada nesta amostra.');
        el(out,'h3','Manifestações em pauta: '+v.sessions.length);v.sessions.forEach(({s,i,mentions})=>sessionCard(out,s,[{...i,mentions}]));
        if(!v.sessions.length)el(out,'p','Nenhuma manifestação localizada nesta amostra.');
      }else{
        const rows=model.history(v,wanted);
        el(out,'p','Cronologia das ocorrências documentadas. Não comprova presença, mandato contínuo ou total de trabalho.','notice');
        if(!rows.length)el(out,'p','Nenhum evento localizado nesta amostra.');
        for(const r of rows){const a=el(out,'article',null,'history-row');const t=el(a,'time',date(r.date)+' · '+r.type);t.dateTime=r.date;el(a,'h3',r.title);el(a,'p',r.detail);official(a,r.source,'Consultar documento oficial ↗')}
      }
      const foot=el(out,'div',null,'source-links');official(foot,p.profile_url,'Perfil na Câmara');internal(foot,'ficha.html?id='+encodeURIComponent(wanted),'Ficha documental completa');
    });
  }
  function stat(parent,p,kind,label,val,small,missing){
    const b=el(parent,'button',null,'stat');b.type='button';b.setAttribute('aria-label',p.name+' — '+label+': '+val+'. Abrir detalhes');
    const head=el(b,'span',label,'stat-label');const arrow=el(head,'span','↗');arrow.setAttribute('aria-hidden','true');el(b,'strong',val,missing?'unavailable':null);el(b,'small',small);b.addEventListener('click',()=>detail(p,kind));
  }
  function card(parent,p){
    const a=el(parent,'article',null,'person'),top=el(a,'div',null,'person-top');
    const initials=p.name.split(/\s+/).slice(0,2).map(x=>x[0]).join('');
    const portrait=el(top,'div',initials,'portrait');portrait.setAttribute('aria-hidden','true');
    try{const u=new URL(p.photo_url);if(u.protocol==='https:'&&u.hostname==='camarateresopolis.com.br'){const img=el(portrait,'img');img.alt='';img.loading='lazy';img.decoding='async';img.onerror=()=>img.remove();img.src=u.href}}catch{}
    const info=el(top,'div');el(info,'h3',p.name);el(info,'p',p.party+(p.office?' · '+p.office:''));
    const m=el(a,'div',null,'stats'),v=model.person(d,model.id(p));
    stat(m,p,'activity','Atuação',v&&v.numbered?String(v.numbered)+' ref.':v&&(v.notes.length||v.sessions.length)?'Outros relatos':v?'Não localizado':'Indisponível',v?(v.notes.length+' sem nº · '+v.sessions.length+' em pauta'):'Amostra documental',!v||!v.numbered);
    stat(m,p,'attendance','Presença','Não validado','Sessões e frequência',true);
    stat(m,p,'pay','Remuneração','Não validado','Mensal e legislatura',true);
    stat(m,p,'vote','Votos','Não validado','Votação nominal',true);
    const bottom=el(a,'div',null,'person-bottom'),button=el(bottom,'button','Ver histórico ↗','dash-button');button.type='button';button.addEventListener('click',()=>detail(p,'history'));official(bottom,p.profile_url,'Perfil oficial ↗');
  }
  function render(){
    const grid=get('person-grid');if(!roster)return;
    const q=model.norm(get('person-query').value),party=get('party-filter').value;
    const rows=roster.records.filter(p=>model.norm(p.name).includes(q)&&(!party||p.party===party)).sort((a,b)=>a.name.localeCompare(b.name,'pt-BR'));
    get('roster-count').textContent=rows.length+' de '+roster.records.length+' perfis institucionais';
    grid.replaceChildren();rows.forEach(p=>card(grid,p));if(!rows.length)el(grid,'p','Nenhum vereador encontrado.');
  }
  get('person-query').addEventListener('input',render);get('party-filter').addEventListener('change',render);
  get('district-form').addEventListener('submit',e=>{
    e.preventDefault();const query=get('district-query').value.trim();if(!query||!d)return;
    const v=model.district(d,query);
    open('Localidade: '+query,out=>{
      el(out,'p',v.docs.length+' minuta(s), '+v.reports.length+' referência(s) numerada(s) e '+v.notes.length+' relato(s) sem número. São menções territoriais, não um total de pedidos ou obras.','notice');
      if(!v.docs.length&&!v.reports.length&&!v.notes.length)el(out,'p','Nenhuma correspondência nesta amostra. Isso não implica que nunca houve solicitações.');
      v.docs.forEach(x=>dossier(out,x));v.reports.forEach(x=>newsCard(out,x));v.notes.forEach(x=>noteCard(out,x));internal(out,'bairros.html','Consultar cadastro de localidades e fontes');
    });
  });
  get('budget-button').addEventListener('click',()=>{if(!d)return;const b=d.annual_budget;open('Dinheiro público · balanço de '+b.year,out=>{
    for(const [label,value] of [['Despesas pagas',b.paid_cents],['Despesas empenhadas',b.committed_cents],['Pessoal e encargos pagos',b.personnel_and_charges_paid_cents]]){const x=el(out,'section',null,'detail-group');el(x,'h3',label);el(x,'strong',money(value),'metric')}
    el(out,'p',b.scope,'notice');for(const s of b.sources){const row=el(out,'p');official(row,s.url+'#page='+s.page,s.title+' · pág. '+s.page)}internal(out,'financeiro.html','Consultar balanço e auditoria financeira');
  })});
  const [rr,dd]=await Promise.allSettled([fetch('data/vereadores.json?v=06',{cache:'no-store'}).then(r=>{if(!r.ok)throw Error();return r.json()}),api.data()]);
  if(dd.status==='fulfilled'){
    d=dd.value;get('budget-value').textContent=money(d.annual_budget.paid_cents);get('budget-button').disabled=false;get('district-button').disabled=false;get('checked').textContent='Evidências verificadas em '+date(d.checked)+'.';
    const historical=get('historical');historical.hidden=false;el(historical,'span','Ocorrência histórica fora do cadastro consultado: ');internal(historical,'ficha.html?id='+encodeURIComponent(d.historical_profile.id),d.historical_profile.name+' · ver documentos');
  }else{get('checked').textContent='Evidências temporariamente indisponíveis. Consulte os documentos oficiais.'}
  if(rr.status==='fulfilled'){roster=rr.value;for(const p of [...new Set(roster.records.map(x=>x.party))].sort((a,b)=>a.localeCompare(b,'pt-BR'))){const opt=el(get('party-filter'),'option',p);opt.value=p}render()}
  else {get('roster-count').textContent='Cadastro indisponível';get('person-grid').textContent='Não foi possível carregar os perfis. Consulte a Câmara Municipal.';official(get('person-grid'),'https://camarateresopolis.com.br/vereadores/',' Cadastro oficial ↗')}
})();
