/* ═══════════════════════════════════════════════════════════
   SentiViz — Application JavaScript
   ═══════════════════════════════════════════════════════════ */
const S={data:null,filtered:null,columns:[],textCol:null,filter:'all',page:1,perPage:12,charts:{},searchTimer:null};

/* ── Tabs ── */
document.querySelectorAll('.nav-tabs button').forEach(b=>b.addEventListener('click',()=>switchTab(b.dataset.tab)));
function switchTab(t){
  document.querySelectorAll('.nav-tabs button').forEach(b=>b.classList.remove('active'));
  document.querySelector(`.nav-tabs button[data-tab="${t}"]`).classList.add('active');
  document.querySelectorAll('.tab-content').forEach(p=>p.classList.remove('active'));
  document.querySelector(`.tab-content[data-panel="${t}"]`).classList.add('active');
}

/* ── Toast ── */
function toast(msg,type='success'){
  const c=document.getElementById('toastContainer'),d=document.createElement('div');
  d.className=`toast toast-${type}`;d.innerHTML=`<span>${type==='success'?'✅':'❌'}</span>${msg}`;
  c.appendChild(d);setTimeout(()=>{d.style.opacity='0';setTimeout(()=>d.remove(),300)},3500);
}

/* ── Loading ── */
function showLoad(t='Analyzing…'){document.getElementById('loadingText').textContent=t;document.getElementById('loading').classList.add('show')}
function hideLoad(){document.getElementById('loading').classList.remove('show')}

/* ── Drag & Drop ── */
const dz=document.getElementById('dropZone');
['dragenter','dragover'].forEach(e=>dz.addEventListener(e,ev=>{ev.preventDefault();dz.classList.add('drag-over')}));
['dragleave','drop'].forEach(e=>dz.addEventListener(e,ev=>{ev.preventDefault();dz.classList.remove('drag-over')}));
dz.addEventListener('drop',ev=>{if(ev.dataTransfer.files.length)uploadFile(ev.dataTransfer.files[0])});
document.getElementById('fileInput').addEventListener('change',ev=>{if(ev.target.files.length)uploadFile(ev.target.files[0])});

/* ── Upload ── */
async function uploadFile(file){
  showLoad('Uploading file…');
  const fd=new FormData();fd.append('file',file);
  try{
    const r=await fetch('/upload',{method:'POST',body:fd});
    const j=await r.json();
    if(j.error){toast(j.error,'error');return}
    onFileLoaded(j);toast(`Loaded "${j.filename}" — ${j.row_count} rows`);
  }catch(e){toast('Upload failed: '+e.message,'error')}
  finally{hideLoad()}
}

async function loadSample(){
  showLoad('Loading sample…');
  try{
    const r=await fetch('/load-sample',{method:'POST'});
    const j=await r.json();
    if(j.error){toast(j.error,'error');return}
    onFileLoaded(j);toast('Sample dataset loaded!');
  }catch(e){toast('Failed: '+e.message,'error')}
  finally{hideLoad()}
}

function onFileLoaded(j){
  const fi=document.getElementById('fileInfo');fi.classList.add('show');
  document.getElementById('fiName').textContent=j.filename;
  document.getElementById('fiMeta').textContent=`${j.row_count} rows · ${j.col_count} columns · ${j.columns.join(', ')}`;
  const pw=document.getElementById('previewWrap');pw.classList.add('show');
  const th=document.querySelector('#previewTable thead'),tb=document.querySelector('#previewTable tbody');
  th.innerHTML='<tr>'+j.columns.map(c=>`<th>${c}</th>`).join('')+'</tr>';
  tb.innerHTML=j.preview.map(r=>'<tr>'+j.columns.map(c=>`<td title="${String(r[c]??'')}">${String(r[c]??'')}</td>`).join('')+'</tr>').join('');
  const sel=document.getElementById('textColSelect');
  sel.innerHTML=j.text_columns.map(c=>`<option value="${c}">${c}</option>`).join('')+
    j.columns.filter(c=>!j.text_columns.includes(c)).map(c=>`<option value="${c}">${c}</option>`).join('');
  document.getElementById('analyzeBar').style.display='flex';
}

/* ── Analyze ── */
async function runAnalysis(){
  const tc=document.getElementById('textColSelect').value;
  if(!tc){toast('Select a text column','error');return}
  showLoad('Running sentiment analysis…');
  try{
    const r=await fetch('/analyze',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({text_column:tc})});
    const j=await r.json();
    if(j.error){toast(j.error,'error');return}
    S.data=j.table_data;S.filtered=[...j.table_data];S.columns=j.columns;S.textCol=j.text_column;
    renderDashboard(j);renderTable();switchTab('dashboard');
    toast(`Done! ${j.total} reviews analyzed.`);
  }catch(e){toast('Analysis failed: '+e.message,'error')}
  finally{hideLoad()}
}

/* ── Dashboard ── */
function renderDashboard(d){
  const ov=d.avg_polarity>0?'POSITIVE':d.avg_polarity<0?'NEGATIVE':'NEUTRAL';
  const oc=d.avg_polarity>0?'m-pos':d.avg_polarity<0?'m-neg':'m-neu';
  document.getElementById('metricsRow').innerHTML=`
    <div class="card metric"><span class="m-label">Total Reviews</span><span class="m-value m-accent">${d.total}</span></div>
    <div class="card metric"><span class="m-label">Overall</span><span class="m-value ${oc}">${ov}</span></div>
    <div class="card metric"><span class="m-label">Positive</span><span class="m-value m-pos">${d.counts.Positive}<span class="m-sub">${d.satisfaction_rate}%</span></span></div>
    <div class="card metric"><span class="m-label">Negative</span><span class="m-value m-neg">${d.counts.Negative}<span class="m-sub">${d.issue_rate}%</span></span></div>
    <div class="card metric"><span class="m-label">Neutral</span><span class="m-value m-neu">${d.counts.Neutral}</span></div>
    <div class="card metric"><span class="m-label">Avg Polarity</span><span class="m-value m-accent">${d.avg_polarity>0?'+':''}${d.avg_polarity}</span></div>`;
  Object.values(S.charts).forEach(c=>c.destroy());S.charts={};
  const fc='#64748b',gc='rgba(0,0,0,0.06)';const co={responsive:true,maintainAspectRatio:true};
  S.charts.pie=new Chart(document.getElementById('chartPie'),{type:'doughnut',data:{labels:['Positive','Negative','Neutral'],datasets:[{data:[d.counts.Positive,d.counts.Negative,d.counts.Neutral],backgroundColor:['#10b981','#f43f5e','#f59e0b'],borderColor:'#fff',borderWidth:3,hoverOffset:8}]},options:{...co,cutout:'62%',plugins:{legend:{labels:{color:fc,font:{family:'Inter',weight:'600'}}}}}});
  S.charts.bar=new Chart(document.getElementById('chartBar'),{type:'bar',data:{labels:['Positive','Negative','Neutral'],datasets:[{data:[d.counts.Positive,d.counts.Negative,d.counts.Neutral],backgroundColor:['rgba(16,185,129,0.65)','rgba(244,63,94,0.65)','rgba(245,158,11,0.65)'],borderColor:['#10b981','#f43f5e','#f59e0b'],borderWidth:2,borderRadius:10}]},options:{...co,plugins:{legend:{display:false}},scales:{y:{ticks:{color:fc},grid:{color:gc}},x:{ticks:{color:fc},grid:{display:false}}}}});
  const bins=buildHist(d.polarity_values,12);
  S.charts.hist=new Chart(document.getElementById('chartHist'),{type:'bar',data:{labels:bins.labels,datasets:[{data:bins.counts,backgroundColor:bins.labels.map(l=>parseFloat(l)>=0?'rgba(16,185,129,0.5)':'rgba(244,63,94,0.5)'),borderColor:bins.labels.map(l=>parseFloat(l)>=0?'#10b981':'#f43f5e'),borderWidth:1,borderRadius:4}]},options:{...co,plugins:{legend:{display:false}},scales:{y:{title:{display:true,text:'Frequency',color:fc},ticks:{color:fc},grid:{color:gc}},x:{title:{display:true,text:'Polarity',color:fc},ticks:{color:fc,font:{size:9}},grid:{display:false}}}}});
  const sd=d.table_data.map(r=>({x:r.polarity,y:r.subjectivity}));
  S.charts.sc=new Chart(document.getElementById('chartScatter'),{type:'scatter',data:{datasets:[
    {label:'Positive',data:d.table_data.filter(r=>r.sentiment==='Positive').map(r=>({x:r.polarity,y:r.subjectivity})),backgroundColor:'rgba(16,185,129,0.55)',pointRadius:5},
    {label:'Negative',data:d.table_data.filter(r=>r.sentiment==='Negative').map(r=>({x:r.polarity,y:r.subjectivity})),backgroundColor:'rgba(244,63,94,0.55)',pointRadius:5},
    {label:'Neutral',data:d.table_data.filter(r=>r.sentiment==='Neutral').map(r=>({x:r.polarity,y:r.subjectivity})),backgroundColor:'rgba(245,158,11,0.55)',pointRadius:5}
  ]},options:{...co,plugins:{legend:{labels:{color:fc}}},scales:{x:{title:{display:true,text:'Polarity',color:fc},ticks:{color:fc},grid:{color:gc}},y:{title:{display:true,text:'Subjectivity',color:fc},ticks:{color:fc},grid:{color:gc}}}}});
  if(d.category_col&&Object.keys(d.category_breakdown).length){
    document.getElementById('catCard').style.display='';document.getElementById('catTitle').textContent='Sentiment by '+d.category_col;
    const cats=Object.keys(d.category_breakdown);
    S.charts.cat=new Chart(document.getElementById('chartCat'),{type:'bar',data:{labels:cats,datasets:[
      {label:'Positive',data:cats.map(c=>d.category_breakdown[c].Positive),backgroundColor:'rgba(16,185,129,0.65)',borderRadius:4},
      {label:'Neutral',data:cats.map(c=>d.category_breakdown[c].Neutral),backgroundColor:'rgba(245,158,11,0.65)',borderRadius:4},
      {label:'Negative',data:cats.map(c=>d.category_breakdown[c].Negative),backgroundColor:'rgba(244,63,94,0.65)',borderRadius:4}
    ]},options:{...co,plugins:{legend:{labels:{color:fc}}},scales:{x:{stacked:true,ticks:{color:fc,maxRotation:45},grid:{display:false}},y:{stacked:true,ticks:{color:fc},grid:{color:gc}}}}});
  }
  if(d.rating_col&&Object.keys(d.rating_distribution).length){
    document.getElementById('rateCard').style.display='';const rl=Object.keys(d.rating_distribution);
    S.charts.rt=new Chart(document.getElementById('chartRate'),{type:'bar',data:{labels:rl.map(l=>'⭐ '+l),datasets:[{data:Object.values(d.rating_distribution),backgroundColor:'rgba(99,102,241,0.55)',borderColor:'#6366f1',borderWidth:2,borderRadius:8}]},options:{...co,plugins:{legend:{display:false}},scales:{y:{ticks:{color:fc},grid:{color:gc}},x:{ticks:{color:fc},grid:{display:false}}}}});
  }
  renderKW('kwPos',d.top_positive_keywords,'pos');renderKW('kwNeg',d.top_negative_keywords,'neg');
  document.getElementById('tabBtnDash').style.opacity='1';document.getElementById('tabBtnExp').style.opacity='1';
}
function buildHist(v,n){const mn=Math.min(...v),mx=Math.max(...v),w=(mx-mn)/n||0.1,c=Array(n).fill(0),l=[];for(let i=0;i<n;i++){const lo=mn+i*w;l.push(lo.toFixed(2));v.forEach(x=>{if(x>=lo&&(i===n-1?x<=lo+w:x<lo+w))c[i]++})}return{labels:l,counts:c}}
function renderKW(id,kw,cls){const c=document.getElementById(id);if(!kw||!kw.length){c.innerHTML='<p style="color:var(--text-d);font-size:.84rem">No keywords found</p>';return}const mx=kw[0][1];c.innerHTML=kw.map(([w,n])=>`<div class="kw-item"><span class="kw-word">${w}</span><div class="kw-bar-wrap"><div class="kw-bar ${cls}" style="width:${n/mx*100}%"></div></div><span class="kw-count">${n}</span></div>`).join('')}

/* ── Table ── */
function renderTable(){if(!S.data)return;const cols=S.columns.filter(c=>c!=='tokens');document.getElementById('dtHead').innerHTML='<tr>'+cols.map(c=>`<th onclick="sortCol('${c}')">${c} ↕</th>`).join('')+'</tr>';S.page=1;renderPage()}
function renderPage(){const data=S.filtered||S.data,tot=data.length,tp=Math.ceil(tot/S.perPage)||1;if(S.page>tp)S.page=tp;const st=(S.page-1)*S.perPage,pg=data.slice(st,st+S.perPage),cols=S.columns.filter(c=>c!=='tokens');
  document.getElementById('dtBody').innerHTML=pg.map(r=>'<tr>'+cols.map(c=>{let v=r[c]??'';if(c==='sentiment'){const cl=v==='Positive'?'badge-pos':v==='Negative'?'badge-neg':'badge-neu';return`<td><span class="badge ${cl}">${v}</span></td>`}if(c==='polarity'){const n=parseFloat(v),co=n>0?'var(--pos)':n<0?'var(--neg)':'var(--neu)';return`<td><span style="color:${co};font-weight:700;font-size:.82rem">${n>0?'+':''}${n.toFixed(4)}</span></td>`}return`<td title="${String(v)}">${String(v)}</td>`}).join('')+'</tr>').join('');
  document.getElementById('pageInfo').textContent=`Page ${S.page} / ${tp}`;document.getElementById('btnPrev').disabled=S.page<=1;document.getElementById('btnNext').disabled=S.page>=tp;document.getElementById('resultCount').textContent=`${tot} result${tot!==1?'s':''}`}
function changePage(d){S.page+=d;renderPage()}
let sDir={};function sortCol(c){sDir[c]=!sDir[c];const d=sDir[c]?1:-1;S.filtered.sort((a,b)=>{const va=a[c]??'',vb=b[c]??'';return typeof va==='number'&&typeof vb==='number'?(va-vb)*d:String(va).localeCompare(String(vb))*d});S.page=1;renderPage()}

/* ── Search ── */
function debounceSearch(){clearTimeout(S.searchTimer);S.searchTimer=setTimeout(doSearch,350)}
async function doSearch(){const q=document.getElementById('searchInput').value;try{const r=await fetch('/search',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({query:q,sentiment_filter:S.filter})});const j=await r.json();if(!j.error){S.filtered=j.results;S.page=1;renderPage()}}catch(e){}}
function setFilter(f,btn){S.filter=f;document.querySelectorAll('.fp').forEach(b=>b.classList.remove('active'));btn.classList.add('active');doSearch()}

/* ── Text Analyzer ── */
async function analyzeCustomText(){const t=document.getElementById('customText').value;if(!t.trim()){toast('Enter text first','error');return}showLoad('Analyzing…');try{const r=await fetch('/analyze-text',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({text:t})});const j=await r.json();if(j.error){toast(j.error,'error');return}
  document.getElementById('textEmpty').classList.add('hidden');document.getElementById('textRes').classList.remove('hidden');
  const deg=90-(j.polarity*90);document.getElementById('gNeedle').style.transform=`rotate(${deg}deg)`;
  const sc=j.sentiment==='Positive'?'var(--pos)':j.sentiment==='Negative'?'var(--neg)':'var(--neu)';
  document.getElementById('gLabel').textContent=j.sentiment.toUpperCase();document.getElementById('gLabel').style.color=sc;
  document.getElementById('gSub').textContent=`Polarity: ${j.polarity>0?'+':''}${j.polarity}`;
  document.getElementById('rsP').textContent=(j.polarity>0?'+':'')+j.polarity;document.getElementById('rsP').style.color=sc;
  document.getElementById('rsS').textContent=j.subjectivity;document.getElementById('rsW').textContent=j.word_count;document.getElementById('rsC').textContent=j.char_count;
  const kd=document.getElementById('textKw');if(j.word_freq.length){const mx=j.word_freq[0][1];kd.innerHTML=j.word_freq.slice(0,6).map(([w,n])=>`<div class="kw-item"><span class="kw-word">${w}</span><div class="kw-bar-wrap"><div class="kw-bar pos" style="width:${n/mx*100}%"></div></div><span class="kw-count">${n}</span></div>`).join('')}else{kd.innerHTML='<p style="color:var(--text-d)">No keywords</p>'}
  toast(`Sentiment: ${j.sentiment} (${j.polarity>0?'+':''}${j.polarity})`);
}catch(e){toast('Failed: '+e.message,'error')}finally{hideLoad()}}

function exportCSV(){window.location.href='/export';toast('Downloading…')}

/* ── Init ── */
document.getElementById('tabBtnDash').style.opacity='.4';document.getElementById('tabBtnExp').style.opacity='.4';
