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
  const api={norm,id,person,history,district};
  if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.DashboardModel=api;
})(globalThis);
