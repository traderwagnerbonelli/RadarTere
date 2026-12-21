'use strict';
(async()=>{
  const api=window.RadarPreview,get=id=>document.getElementById(id),wanted=new URLSearchParams(location.search).get('id');
  const {el,link,date,dossier,sessionCard,newsCard,noteCard}=api;
  const status=get('status'),profile=get('profile'),activities=get('activities'),mandates=get('mandates'),localities=get('localities'),mentions=get('session-mentions'),news=get('profile-news');
  try{
    const res=await fetch('data/vereadores.json?v=06',{cache:'no-store'});if(!res.ok)throw Error();
    const roster=await res.json(),p=roster.records.find(x=>new URL(x.profile_url).pathname.split('/').filter(Boolean).pop()===wanted);
    let d=null;try{d=await api.data()}catch{}
    const historical=d&&d.historical_profile.id===wanted?d.historical_profile:null;
    if(!p&&!historical){status.textContent='Perfil não encontrado. Retorne à lista.';return}
    const card=el(profile,'section',null,'panel');
    el(card,'h1',p?p.name:historical.name);
    if(p){
      status.textContent='Cadastro institucional consultado em '+date(roster.checked);
      el(card,'p',p.party+(p.office?' · '+p.office:''));
      if(p.photo_url){const u=new URL(p.photo_url);if(u.protocol==='https:'&&u.hostname==='camarateresopolis.com.br'){const im=document.createElement('img');im.alt='Retrato institucional de '+p.name;im.style.cssText='width:180px;max-width:100%;display:block;border-radius:8px';im.onerror=()=>im.remove();im.src=u.href;card.append(im);el(card,'small','Foto: Câmara Municipal de Teresópolis')}}
      link(card,p.profile_url,'Perfil oficial e canais de contato');
    }else{
      status.textContent='Perfil histórico, fora do cadastro institucional consultado';
      el(card,'p','Convocação e posse documentadas; situação atual não determinada.');
      link(card,historical.source,'Notícia institucional da posse');
    }
    const election=d?.election, result=election?.records.find(x=>x.id===wanted);
    if(result){el(card,'h2','Votos recebidos em 2024');el(card,'p',result.votes_received.toLocaleString('pt-BR')+' votos no 1º turno','metric');el(card,'p',election.scope,'muted');link(card,election.catalog,'Fonte oficial TSE');}
    el(card,'p','Presença e votação nominal em plenário: não validadas.');
    if(!d){[mandates,activities,localities,mentions,news].forEach(x=>el(x,'p','Evidência temporariamente indisponível.'));return}
    const people=Object.fromEntries(d.people.map(x=>[x.id,x.name]));
    const ev=d.mandate_events.filter(x=>x.person_ids.includes(wanted)||x.related_id===wanted).sort((a,b)=>a.date.localeCompare(b.date));
    if(!ev.length)el(mandates,'p','Não há evento específico nesta amostra. Não implica ausência de exercício.');
    for(const e of ev){
      const a=el(mandates,'article',null,'timeline');el(a,'small',date(e.date),'muted');
      let title=e.title;
      if(e.related_id===wanted)title+=': '+e.person_ids.map(i=>people[i]).join(', ');
      el(a,'h3',title);if(e.act)el(a,'p',e.act+(e.page?' · página '+e.page:''));
      if(e.related_id&&e.related_id!==wanted){const q=el(a,'p','Perfil relacionado: ');link(q,'ficha.html?id='+encodeURIComponent(e.related_id),people[e.related_id],true)}
      el(a,'p',e.limit);link(a,e.source,'Documento oficial · publicação de '+date(e.published));
    }
    let found=0;
    for(const s of d.sessions){
      const items=s.items.filter(i=>i.mentions.some(m=>m.id===wanted)).map(i=>({...i,mentions:i.mentions.filter(m=>m.id===wanted)}));
      if(items.length){found+=items.length;sessionCard(mentions,s,items)}
    }
    if(!found)el(mentions,'p','Nenhuma manifestação identificada nesta amostra. Não comprova ausência de participação.');
    const reports=d.news_records.filter(r=>r.person?.id===wanted||(r.timeline??[]).some(e=>e.person?.id===wanted));
    if(!reports.length)el(news,'p','Nenhum registro atribuído nesta amostra de notícias, sem inferir ausência de atividade.');
    reports.forEach(r=>newsCard(news,r));
    const notes=d.news_notes.filter(r=>r.people.some(p=>p.id===wanted));notes.forEach(r=>noteCard(get('profile-notes'),r));if(!notes.length)el(get('profile-notes'),'p','Nenhuma referência sem número associada nesta amostra.');
    const docs=d.dossiers.filter(x=>x.authors.some(a=>a.id===wanted));
    if(!docs.length){el(activities,'p','Nenhum dossiê associado nesta amostra. Isso não significa ausência de atividade parlamentar.');el(localities,'p','Nenhuma referência territorial associada nesta amostra.');}
    for(const doc of docs){
      dossier(activities,doc);
      const b=el(localities,'article',null,'card');el(b,'h3',doc.id+' — '+doc.title);
      const list=el(b,'div',null,'labels');doc.localities.forEach(l=>el(list,'span',l.label,'label'+(l.postal_match?'':' pending')));
      el(b,'p','Abrangência da mesma proposta, não solicitações distintas.');link(b,doc.pdf,'Minuta oficial');
    }
  }catch{status.textContent='Não foi possível carregar o cadastro.'}
})();
