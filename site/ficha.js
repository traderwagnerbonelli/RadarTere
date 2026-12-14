'use strict';
const status=document.getElementById('status'),profile=document.getElementById('profile'),activities=document.getElementById('activities');
const wanted=new URLSearchParams(location.search).get('id');
const norm=s=>s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().trim();
function add(parent,tag,value){const e=document.createElement(tag);e.textContent=value;parent.append(e);return e}
function link(parent,url,label){const u=new URL(url);if(u.protocol!=='https:'||u.hostname!=='camarateresopolis.com.br')return;const e=add(parent,'a',label);e.href=u.href;e.rel='noopener noreferrer';}
async function load(path){const r=await fetch(path,{cache:'no-store'});if(!r.ok)throw Error('fetch');return r.json()}
async function main(){const d=await load('data/vereadores.json');const p=d.records.find(x=>new URL(x.profile_url).pathname.split('/').filter(Boolean).pop()===wanted);if(!p){status.textContent='Vereador não encontrado. Retorne à lista.';return}
status.textContent='Cadastro institucional · '+d.checked;
const card=document.createElement('section');card.className='panel';profile.append(card);add(card,'h1',p.name);add(card,'p',p.party+(p.office?' · '+p.office:''));if(p.photo_url){const u=new URL(p.photo_url);if(u.protocol==='https:'&&u.hostname==='camarateresopolis.com.br'){const im=document.createElement('img');im.alt='Retrato institucional de '+p.name;im.style.cssText='width:180px;max-width:100%;display:block;border-radius:8px';im.onerror=()=>im.remove();im.src=u.href;card.append(im);add(card,'small','Foto: Câmara Municipal de Teresópolis')}}
link(card,p.profile_url,'Perfil oficial e canais de contato');add(card,'p','Presença e votação nominal: não validadas.');
try{const data=await load('data/propostas.json');const rows=data.records.filter(x=>norm(x.author)===norm(p.name));if(!rows.length)add(activities,'p','Nenhuma atividade nesta amostra; isso não significa ausência de atividade parlamentar.');for(const x of rows){const a=document.createElement('article');a.className='card';add(a,'h3',x.id+' — '+x.description);add(a,'p','Sessão: '+x.session_date);link(a,x.source,'Fonte institucional')}}catch{add(activities,'p','Amostra indisponível.')}
}main().catch(()=>{status.textContent='Não foi possível carregar o cadastro.'});