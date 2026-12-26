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
      ['Atuação documentada','A atuação reúne registros documentais de diversas naturezas. A seção por finalidade conta apenas proposições e atos explicitamente identificados, separando numerados e sem número no detalhe. Manifestações e sugestões não entram nessa contagem.'],
      ['Presença e votação','A frequência exige listas de presença e total de sessões conciliados. Votos individuais explicitamente relatados pela Câmara aparecem como amostra separada, nunca como total nominal.'],
      ['Remuneração','O card mostra a média mensal do salário-base do cargo, a partir da última competência documentada. Não é valor nominal nem pagamento efetivo. Os valores individuais e acumulados ainda aguardam conciliação.'],
      ['Histórico','Linha cronológica dos fatos documentados nesta amostra; não representa todas as atividades realizadas.']
    ]){const x=el(out,'section',null,'detail-group');el(x,'h3',heading);el(x,'p',desc)}
    internal(out,'transparencia.html','Consultar fontes, limites e cobertura');
  }
  get('method-button').addEventListener('click',()=>open('Como ler os cards?',method));
  function resultList(out,rows,{classified=false}={}){
    const controls=el(out,'section',null,'record-controls');
    const topicBar=el(controls,'div',null,'topic-bar');topicBar.setAttribute('role','group');topicBar.setAttribute('aria-label','Filtrar por assunto');
    const topics=[...new Set(rows.map(r=>r.theme))].sort((a,b)=>a.localeCompare(b,'pt-BR'));
    let selected='', buttons=[];
    for(const topic of ['',...topics]){
      const btn=el(topicBar,'button',(topic||'Todos')+' ('+rows.filter(r=>!topic||r.theme===topic).length+')','topic-button');
      btn.type='button';btn.setAttribute('aria-pressed',String(!topic));buttons.push({btn,topic});btn.addEventListener('click',()=>{selected=topic;buttons.forEach(x=>x.btn.setAttribute('aria-pressed',String(x.topic===selected)));refresh()});
    }
    const fields=el(controls,'div',null,'record-fields');
    const label=el(fields,'label','Buscar nesta lista');const q=el(label,'input');q.type='search';q.placeholder='Assunto, bairro, número...';
    const typeLabel=el(fields,'label','Tipo de registro');const kind=el(typeLabel,'select');const all=el(kind,'option','Todos os tipos');all.value='';
    for(const t of [...new Set(rows.map(r=>r.kind))].sort()){const opt=el(kind,'option',t);opt.value=t}
    const status=el(out,'p',null,'results-status');status.setAttribute('role','status');
    const list=el(out,'div',null,'record-list');
    function refresh(){
      const selectedRows=model.evidenceFilter(rows,selected,kind.value,q.value);
      status.textContent=selectedRows.length+' de '+rows.length+' registros exibidos nesta amostra.';
      list.replaceChildren();
      if(!selectedRows.length)el(list,'p','Nenhum registro correspondente nesta amostra.','muted');
      for(const r of selectedRows){
        const a=el(list,'article',null,'record-item');
        const meta=el(a,'div',null,'record-meta');el(meta,'span',r.theme,'record-topic');el(meta,'span',date(r.date));el(meta,'span',r.number||'Nº não informado');
        el(a,'h3',r.title);if(classified&&r.people.length)el(a,'p','Parlamentares: '+r.people.join(', '),'record-people');el(a,'p',r.kind+' · '+r.detail);
        if(r.localities.length)el(a,'p','Localidades: '+r.localities.join(', '),'record-localities');
        const links=el(a,'div',null,'record-links');for(const item of r.links){const anchor=official(links,item.url,item.label+' ↗');if(anchor){anchor.target='_blank';anchor.rel='noopener noreferrer'}}
      }
    }
    q.addEventListener('input',refresh);kind.addEventListener('change',refresh);refresh();
  }
  function categoryDetail(cat,p=null){
    const rows=model.categoryRows(model.classifiedRows(d,p?model.id(p):null),cat.id);
    open((p?p.name+' · ':'')+cat.label,out=>{
      const n=rows.filter(r=>r.number).length;
      el(out,'p',rows.length?rows.length+' ato(s) identificado(s) · '+n+' com número · '+(rows.length-n)+' sem número':'Nenhum ato identificado nesta amostra','metric');
      el(out,'p','Amostra parcial de fontes oficiais, não o total da legislatura. A categoria é editorial. Uma matéria conjunta é contada uma vez no total geral, mas aparece em cada perfil vinculado. Não indica execução, aprovação ou eficiência.','notice');
      if(rows.length)resultList(out,rows,{classified:true});else el(out,'p','A ausência de registro aqui não significa que o vereador ou a Câmara não tenha apresentado proposições.');
      if(cat.id==='honor'&&!p){
        const context=el(out,'section',null,'detail-group');
        el(context,'h3','Outros números divulgados pela Câmara');
        el(context,'p','São agraciados em cerimônias, não proposições individuais. Não foram somados aos atos acima.');
        const list=el(context,'ul');
        for(const [label,source] of [['54 personalidades e entidades agraciadas em 29/04/2025','https://camarateresopolis.com.br/camara-municipal-realiza-sessao-solene-de-homenagens-do-mes-de-abril/'],['85 agraciados na sessão de 03/07/2025','https://camarateresopolis.com.br/camara-de-teresopolis-celebra-134-anos-do-municipio-em-sessao-solene-com-homenagens/']]){
          const li=el(list,'li',label+' · ');official(li,source,'Consultar Câmara ↗');
        }
      }
      if(p)official(out,p.profile_url,'Perfil oficial na Câmara ↗');
      internal(out,'propostas.html','Consultar demais registros e sessões');
    });
  }
  function purposeSummary(){
    const root=get('purpose-grid');if(!d)return;
    const rows=model.classifiedRows(d);const numbered=rows.filter(r=>r.number).length;
    get('purpose-coverage').textContent=rows.length+' atos identificados: '+numbered+' com número e '+(rows.length-numbered)+' sem número, em uma amostra de fontes oficiais. Não representa o total da Câmara.';
    root.replaceChildren();
    for(const cat of model.categories){
      const matched=model.categoryRows(rows,cat.id);
      const a=el(root,'article',null,'purpose-tile purpose-'+cat.id);
      el(a,'h3',cat.label);el(a,'strong',matched.length?String(matched.length):'—','purpose-number');
      el(a,'small',matched.length?'Identificados na amostra':'Sem ato identificado');
      el(a,'p',cat.description);
      const b=el(a,'button','Ver todas ↗','purpose-link');b.type='button';b.setAttribute('aria-label','Ver todas: '+cat.label);b.addEventListener('click',()=>categoryDetail(cat));
    }
  }
  function attendanceRows(p){return (d?.reported_attendance||[]).filter(r=>r.person_id===model.id(p))}
  function voteRows(p){return (d?.reported_votes||[]).filter(r=>r.person_id===model.id(p))}
  function voteDetail(out,p,nonYes){
    const rows=voteRows(p);
    el(out,'p','Amostra de votos individuais explicitamente noticiados pela Câmara. Não é a lista nominal completa da legislatura.','notice');
    const counts=el(out,'div',null,'vote-counts');
    for(const [choice,label] of [['Sim','Votos “sim” localizados'],['Não','Votos “não” localizados']]){
      const n=rows.filter(r=>r.choice===choice).length,box=el(counts,'div');
      el(box,'strong',n?String(n):'—');el(box,'small',label);
    }
    const filters=el(out,'div',null,'topic-bar');filters.setAttribute('role','group');filters.setAttribute('aria-label','Filtrar votos documentados');
    const status=el(out,'p',null,'results-status');status.setAttribute('role','status');
    const list=el(out,'div',null,'record-list');
    let selected=nonYes?'nonYes':'all',buttons=[];
    function refresh(){
      buttons.forEach(([key,b])=>b.setAttribute('aria-pressed',String(key===selected)));
      const records=rows.filter(r=>selected==='all'||(selected==='nonYes'?r.choice!=='Sim':r.choice===selected));
      status.textContent=records.length?records.length+' registro(s) localizado(s) nesta amostra.':'Nenhum registro localizado neste filtro. Isso não equivale a zero votos.';
      list.replaceChildren();
      for(const r of records){
        const a=el(list,'article',null,'record-item');
        const meta=el(a,'div',null,'record-meta');el(meta,'span','Votou '+r.choice.toLowerCase(),'vote-choice');el(meta,'span',date(r.date));el(meta,'span',r.proposal_id);
        el(a,'h3',r.title);el(a,'p','Proposta: '+r.author_type+' · '+r.source_kind);el(a,'p',r.limit);
        const links=el(a,'div',null,'record-links');official(links,r.source,'Abrir na Câmara ↗');official(links,r.agenda,'Pauta oficial (PDF) ↗');
        const followups=(d?.sessions||[]).flatMap(s=>s.items||[]).find(i=>i.id===r.proposal_id)?.followups||[];
        for(const event of followups){const line=el(a,'p',date(event.date)+' · '+event.status+' · ');official(line,event.source,'Consultar notícia posterior ↗')}
      }
    }
    for(const [key,label] of [['all','Todos'],['Sim','Sim'],['nonYes','Não votou sim'],['Não','Não'],['Abstenção','Abstenção']]){
      const b=el(filters,'button',label,'topic-button');b.type='button';buttons.push([key,b]);b.addEventListener('click',()=>{selected=key;refresh()});
    }
    refresh();internal(out,'transparencia.html','Consultar cobertura documental');
  }
  function detail(p,kind,nonYes=false){
    const wanted=model.id(p),v=model.person(d,wanted);
    const labels={activity:'Atuação documentada',local:'Referências nos bairros',projects:'Projetos de lei numerados',attendance:'Presença em sessões',pay:'Remuneração',vote:'Votos em plenário',election:'Votos recebidos em 2024',history:'Histórico documentado'};
    open(p.name+' · '+labels[kind],out=>{
      if(kind==='election'){
        const e=d?.election,r=e?.records.find(x=>x.id===wanted);
        if(!r){el(out,'p','Dados eleitorais indisponíveis nesta consulta.','notice');return}
        el(out,'p',r.votes_received.toLocaleString('pt-BR')+' votos','metric');
        el(out,'p',e.scope,'notice');
        el(out,'p','1º turno · Zonas '+r.zones.join(' e ')+' · Conferência em '+date(e.checked));
        const sources=el(out,'div',null,'source-links');official(sources,e.catalog,'Dados abertos TSE');official(sources,e.source,'Arquivo oficial CSV/ZIP');official(sources,e.run,'Execução de auditoria');
        const dt=el(out,'details');el(dt,'summary','Rastreabilidade do arquivo');el(dt,'p','SHA-256: '+e.sha256,'hash');
      }else if(kind==='vote'){
        voteDetail(out,p,nonYes);
      }else if(kind==='attendance'){
        const rows=attendanceRows(p);
        el(out,'p','Frequência não calculada','metric');
        el(out,'p','Não dispomos de listas de presença e do total de sessões oficialmente conciliados. Registros noticiados são evidências pontuais; ausência de informação não é ausência em plenário.','notice');
        if(rows.length){
          const list=el(out,'div',null,'record-list');
          for(const r of rows){
            const a=el(list,'article',null,'record-item');
            el(a,'p',date(r.date)+' · '+r.session_kind,'record-meta');
            el(a,'h3',r.status);el(a,'p',r.reference);
            el(a,'p',r.limit);
            official(a,r.source,'Abrir na Câmara ↗');
          }
        }else el(out,'p','Nenhum registro individual localizado nesta amostra. Isso não significa frequência integral.');
        internal(out,'transparencia.html','Consultar cobertura documental');
      }else if(kind==='pay'){
        const ref=d?.parliamentary_base?.monthly_reference;
        el(out,'p',ref?money(ref.mean_cents):'Não validado','metric');
        if(ref){el(out,'p','Média mensal do salário-base do cargo · '+ref.competence.split('-').reverse().join('/'));el(out,'p',money(ref.total_cents)+' ÷ '+ref.records+' vínculos registrados na folha.');el(out,'p',ref.scope,'notice');official(out,ref.source_run,'Execução de auditoria da competência');}
        el(out,'p','O valor mensal individual e o acumulado do parlamentar ainda não foram liberados: é necessário validar o exercício do mandato, o vínculo e a natureza dos valores. Não significa que não houve pagamento.','notice');
        if(d){const names=['Jan','Fev','Mar','Abr','Mai','Jun','Jul','Ago','Set','Out','Nov','Dez'];el(out,'h3','Cobertura da folha da Câmara (não individual)');
          for(const y of d.payroll.years){const box=el(out,'section',null,'calendar-year');el(box,'h3',y.year+' · '+y.months.length+' de 12 competências');const cal=el(box,'div',null,'months');names.forEach((n,i)=>{const yes=y.months.includes(i+1);const m=el(cal,'span',n+(yes?' ✓':''),'month'+(yes?' found':''));m.setAttribute('aria-label',n+': '+(yes?'referência localizada':'não localizada'))});official(box,y.evidence,'Execução de auditoria')}
        }
        official(out,'https://contabilidadeteresopolis.oppcloud.com.br/transparenciacamara/?AcessoIndividual=LnkServidores','Consultar folha oficial na Câmara');el(out,'p');internal(out,'financeiro.html','Consultar auditoria financeira e balanço');
      }else if(!v){el(out,'p','Evidências temporariamente indisponíveis; consulte as fontes oficiais.','notice')}
      else if(['activity','local','projects'].includes(kind)){
        el(out,'p','Amostra de documentos e notícias oficiais, não o total de pedidos ou de trabalho. Os assuntos são classificados pelo Radar; o link identifica a fonte disponível.','notice');
        const rows=model.viewRows(model.activityRows(v,wanted),kind);
        resultList(out,rows);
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
    const records=model.activityRows(v,model.id(p));
    stat(m,p,'activity','Atuação',v?(records.length?records.length+' registros':'Não localizado'):'Indisponível','Nesta amostra',!v||!records.length);
    const attendance=attendanceRows(p);
    stat(m,p,'attendance','Presença',attendance.length?attendance.length+' registro noticiado':'Não validado','Frequência não calculada',true);
    const pay=d?.parliamentary_base?.monthly_reference;
    stat(m,p,'pay','Salário-base médio',pay?money(pay.mean_cents):'Não validado',pay?'Média do cargo · '+pay.competence.split('-').reverse().join('/'):'Referência mensal',!pay);
    const votes=voteRows(p);
    stat(m,p,'vote','Votos em plenário',votes.length?votes.length+' voto noticiado':'Não validado',votes.length?'Amostra · notícia oficial':'Votação nominal',!votes.length);
    const quick=el(a,'div',null,'record-shortcuts');
    const election=d?.election?.records.find(x=>x.id===model.id(p));
    const eb=el(quick,'button',null,'record-shortcut');eb.type='button';el(eb,'span','Votos recebidos em 2024');el(eb,'strong',election?election.votes_received.toLocaleString('pt-BR'):'—');el(eb,'span','↗');eb.addEventListener('click',()=>detail(p,'election'));
    for(const [scope,label] of [['local','Referências nos bairros'],['projects','Projetos de lei numerados']]){
      const count=model.viewRows(records,scope).length;
      const btn=el(quick,'button',null,'record-shortcut');btn.type='button';el(btn,'span',label);el(btn,'strong',v&&count?String(count):'—');el(btn,'span','↗');btn.setAttribute('aria-label',p.name+' — '+label+': '+(v?(count||'nenhum localizado na amostra'):'indisponível'));btn.addEventListener('click',()=>detail(p,scope));
    }
    const purposes=el(a,'section',null,'person-purposes');
    el(purposes,'h4','Proposições e atos por finalidade');
    el(purposes,'p','Identificados na amostra · — = não localizado','purpose-note');
    const classified=model.classifiedRows(d,model.id(p));
    for(const cat of model.categories){
      const count=model.categoryRows(classified,cat.id).length;
      const b=el(purposes,'button',null,'purpose-row purpose-'+cat.id);b.type='button';b.setAttribute('aria-label',p.name+' — '+cat.label+': '+(d?(count?count+' identificados na amostra':'nenhum identificado na amostra'):'dados indisponíveis'));
      el(b,'span',cat.label);el(b,'strong',count?String(count):'—');el(b,'span','›');b.disabled=!d;b.addEventListener('click',()=>categoryDetail(cat,p));
    }
    const vb=el(a,'button','Ver quando não votou sim ↗','vote-cta');vb.type='button';vb.setAttribute('aria-label',p.name+' — ver votos não favoráveis documentados');vb.addEventListener('click',()=>detail(p,'vote',true));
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
      el(out,'p','Menções territoriais em documentos e notícias oficiais. Não representam a quantidade de pedidos formais ou obras executadas.','notice');
      resultList(out,model.activityRows(v));
      internal(out,'bairros.html','Consultar cadastro de localidades e fontes');
    });
  });
  function followDetail(records,label){
    const contacts=d.citizen_followup.contacts;
    const ids=[...new Set(records.flatMap(r=>r.people.map(p=>p.id)))];
    open(label,out=>{
      el(out,'p','Documentos da Câmara permitem cobrar informações, mas não comprovam que o serviço esteja pendente ou tenha sido executado.','notice');
      const panel=el(out,'section',null,'follow-contact');
      el(panel,'h3','Peça informações ao gabinete');
      const lab=el(panel,'label','Gabinete');lab.htmlFor='follow-recipient';
      const select=el(panel,'select');select.id='follow-recipient';
      ids.forEach(id=>{const opt=el(select,'option',contacts[id]?.name||records.flatMap(r=>r.people).find(p=>p.id===id)?.name||id);opt.value=id});
      const ml=el(panel,'label','Mensagem editável');ml.htmlFor='follow-message';
      const message=el(panel,'textarea');message.id='follow-message';message.rows=7;
      const actions=el(panel,'div',null,'follow-actions');
      const email=el(actions,'a','Abrir e-mail','dash-button');
      const share=el(actions,'a','Compartilhar no WhatsApp','dash-button');share.target='_blank';share.rel='noopener noreferrer';
      const copy=el(actions,'button','Copiar mensagem','dash-button');copy.type='button';
      const status=el(panel,'p',null,'results-status');status.setAttribute('role','status');
      const details=el(panel,'div',null,'contact-detail');
      function updateLinks(){
        const c=contacts[select.value];
        if(c?.email){email.hidden=false;email.href='mailto:'+c.email+'?subject='+encodeURIComponent('Acompanhamento de solicitação — '+label)+'&body='+encodeURIComponent(message.value)}
        else {email.hidden=true;email.removeAttribute('href')}
        share.href='https://wa.me/?text='+encodeURIComponent(message.value);
      }
      function selectContact(){
        const c=contacts[select.value],name=c?.name||select.selectedOptions[0]?.textContent||'gabinete';
        const linked=records.filter(r=>r.people.some(p=>p.id===select.value));
        message.value='Olá, '+name+'. Gostaria de acompanhar '+(linked.length===1?'a solicitação':'as solicitações')+' abaixo, divulgada(s) pela Câmara Municipal de Teresópolis.\n\n'+linked.map(r=>date(r.date)+' — '+r.title+'\n'+r.source).join('\n\n')+'\n\nHouve resposta do órgão responsável? Qual é a situação atual e existe previsão de atendimento? Agradeço a informação.\n\nRadar Terê: https://traderwagnerbonelli.github.io/RadarTere/';
        details.replaceChildren();
        if(c){el(details,'p',c.email?'E-mail divulgado: '+c.email:'E-mail não localizado na ficha oficial.');el(details,'p','Telefone do gabinete: '+c.phone);official(details,c.source,'Conferir contato oficial ↗')}
        else el(details,'p','Contato de gabinete ainda não validado.');
        updateLinks();
      }
      select.addEventListener('change',selectContact);message.addEventListener('input',updateLinks);
      copy.addEventListener('click',async()=>{try{await navigator.clipboard.writeText(message.value);status.textContent='Mensagem copiada.'}catch{message.focus();message.select();status.textContent='Texto selecionado; copie pelo teclado.'}});
      selectContact();
      el(out,'h3','Registros que fundamentam a consulta');
      const list=el(out,'div',null,'record-list');
      for(const r of records){const row=el(list,'article',null,'record-item');el(row,'p',date(r.date)+' · '+r.topic,'record-meta');el(row,'h3',r.title);el(row,'p',r.kind);el(row,'p',r.people.map(p=>p.name+' — '+p.role).join('; '));official(row,r.source,'Abrir na Câmara ↗')}
    });
  }
  function showFollowups(){
    const data=d?.citizen_followup;if(!data)return;
    const recurring=get('recurrence-grid'),cases=get('follow-grid');
    recurring.replaceChildren();cases.replaceChildren();
    get('recurrence-status').textContent=data.recurrences.length?'Agrupamento de matérias distintas por via, localidade e tema. Não comprova falta de atendimento.':'Ainda não há pedidos formais distintos confirmados para a mesma via, localidade e assunto na amostra. Isso não significa que não existam.';
    function followCard(parent,records,label,topic,badge,detail){
      const card=el(parent,'article',null,'follow-card');el(card,'p',badge,'follow-eyebrow');el(card,'h3',label);el(card,'p',topic,'follow-topic');el(card,'p',detail);
      const btn=el(card,'button','Consultar e cobrar resposta ↗','dash-button');btn.type='button';btn.addEventListener('click',()=>followDetail(records,label));
    }
    for(const group of data.recurrences)followCard(recurring,group.records,group.street+' · '+group.locality,group.topic,group.count+' pedidos distintos', 'De '+date(group.records.at(-1).date)+' a '+date(group.records[0].date));
    for(const r of data.cases)followCard(cases,[r],r.locality,r.topic,'Registro pontual · '+date(r.date),r.title);
  }
  get('budget-button').addEventListener('click',()=>{if(!d)return;const b=d.parliamentary_base;open('Salário-base registrado · vereadores',out=>{
    el(out,'p',money(b.total_cents),'metric');el(out,'p',b.scope,'notice');
    for(const y of b.years){const x=el(out,'section',null,'detail-group');el(x,'h3',y.year+' · '+y.months+' competências');el(x,'strong',money(y.total_cents),'metric');official(x,y.source_run,'Conferir coleta oficial ↗');el(x,'p','SHA-256: '+y.sha256,'hash')}
    official(out,b.source,'Consultar folha da Câmara ↗');el(out,'p','O pagamento efetivo depende de confirmação documental adicional. Não há extrapolação de valores nem projeção diária.');internal(out,'financeiro.html','Consultar auditoria e despesas institucionais');
  })});
  const [rr,dd]=await Promise.allSettled([fetch('data/vereadores.json?v=06',{cache:'no-store'}).then(r=>{if(!r.ok)throw Error();return r.json()}),api.data()]);
  if(dd.status==='fulfilled'){
    d=dd.value;purposeSummary();showFollowups();get('budget-value').textContent=money(d.parliamentary_base.total_cents);get('budget-scope').textContent=d.parliamentary_base.competences+' competências documentadas · salário-base, não pagamento efetivo.';get('budget-button').disabled=false;get('district-button').disabled=false;get('checked').textContent='Evidências verificadas em '+date(d.checked)+'.';
    const historical=get('historical');historical.hidden=false;el(historical,'span','Ocorrência histórica fora do cadastro consultado: ');internal(historical,'ficha.html?id='+encodeURIComponent(d.historical_profile.id),d.historical_profile.name+' · ver documentos');
  }else{get('purpose-coverage').textContent='Evidências indisponíveis nesta consulta.';get('checked').textContent='Evidências temporariamente indisponíveis. Consulte os documentos oficiais.'}
  if(rr.status==='fulfilled'){roster=rr.value;for(const p of [...new Set(roster.records.map(x=>x.party))].sort((a,b)=>a.localeCompare(b,'pt-BR'))){const opt=el(get('party-filter'),'option',p);opt.value=p}render()}
  else {get('roster-count').textContent='Cadastro indisponível';get('person-grid').textContent='Não foi possível carregar os perfis. Consulte a Câmara Municipal.';official(get('person-grid'),'https://camarateresopolis.com.br/vereadores/',' Cadastro oficial ↗')}
})();
