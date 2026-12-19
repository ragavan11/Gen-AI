const id = name => document.getElementById(name);
let last = null;
const sample = 'Order,Channel,Units,Revenue,Cost\nA01,Organic,12,480,145\nA02,Search,6,300,100\nA03,Social,9,360,130\nA04,Organic,15,750,270\nA05,Social,8,320,\nA06,Search,2,100,40\nA06,Search,2,100,40\nA07,Return,-1,-50,0';
const number = n=>n.toLocaleString('en-IN',{maximumSignificantDigits:7});
function add(parent,tag,text='') {
  const el=document.createElement(tag);
  el.textContent=text;
  parent.append(el);
  return el;
}
function render(data) {
  const out=id('result'), r=data.report;
  out.replaceChildren();
  const stats=add(out,'div');stats.className='stats';
  for (const key of ['rows','columns','blanks','duplicates']) {
    const card=add(stats,'div');
    add(card,'small',key.toUpperCase());add(card,'strong',number(r[key]));
  }
  add(out,'h3','Suggested checks');
  const list=add(out,'ul');
  data.actions.forEach(a=>add(list,'li',a));
  if(data.commentary){
    add(out,'h3','Model commentary • verify before using');
    add(out,'p',data.commentary);
  }
  add(out,'h3','Column details');
  add(out,'p','Missing values are excluded from numeric statistics. Repeated rows are included.');
  for (const f of r.fields) {
    const row=add(out,'div');row.className='field';
    const left=add(row,'div');
    add(left,'b',f.name);add(left,'small',f.kind+' • '+number(f.distinct)+' distinct');
    const right=add(row,'div');
    add(right,'b',number(f.missing)+' blank');
    const bar=add(right,'progress');bar.max=r.rows;bar.value=r.rows-f.missing;
    bar.setAttribute('aria-label','Populated cells in '+f.name);
    if(f.kind==='number') add(row,'p',['total','mean','median','minimum','maximum'].map(k=>k+' '+number(f[k])).join('   /   '));
    if(f.kind==='text') add(row,'p','Most frequent value appears '+number(f.most_frequent_count)+' times');
  }
}
function reset(){
  id('result').textContent='Select Analyse data to refresh the profile.';
  id('error').textContent='';last=null;id('save').disabled=true;
}
fetch('/settings').then(r=>r.json()).then(s=>{
  if(s.configured){
    id('online').disabled=false;
    id('notice').textContent='Optional model mode sends column names and aggregate statistics to your configured server. Use only non-sensitive data.';
  }
});
id('data').oninput=()=>{id('file').value='';reset()};
id('sample').onclick=()=>{id('data').value=sample;id('data').oninput();id('run').click()};
id('file').onchange=async()=>{
  const file=id('file').files[0];
  if(!file)return;
  reset();id('data').value='';
  if(file.size>1000000){id('error').textContent='Choose a file up to 1 MB.';return;}
  try{id('data').value=new TextDecoder('utf-8',{fatal:true}).decode(await file.arrayBuffer())}
  catch{id('error').textContent='Unable to read this file. Save a UTF-8 CSV and retry.'}
};
id('run').onclick=async()=>{
  reset();
  const buttons=['run','sample','data','file'];
  buttons.forEach(k=>id(k).disabled=true);
  id('result').textContent='Calculating…';
  try{
    const res=await fetch('/api',{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({csv:id('data').value,online:id('online').checked})});
    const data=await res.json();
    if(!res.ok)throw Error(data.error||'Check the file.');
    render(data);last=data;id('save').disabled=false;
  }catch(e){id('result').textContent='';id('error').textContent=e.message}
  finally{buttons.forEach(k=>id(k).disabled=false)}
};
id('save').onclick=()=>{
  if(!last)return;
  const a=document.createElement('a');
  a.href=URL.createObjectURL(new Blob([JSON.stringify(last,null,2)],{type:'application/json'}));
  a.download='fieldnote.json';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000);
};
id('sample').click();
