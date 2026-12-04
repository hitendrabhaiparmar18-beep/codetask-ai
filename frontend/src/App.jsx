import React, { useState, useEffect } from 'react';
import { supabase } from './supabase';
import AuthPage from './AuthPage';
import{LayoutDashboard,GitBranch,ListChecks,ShieldCheck,Settings,Search,Bell,Sparkles,ArrowUpRight,CircleCheck,Clock3,AlertTriangle,Github,FileCode2,Zap,Download,ChevronRight,Code2,ClipboardList,Target,FlaskConical}from'lucide-react';

const demoTasks=[
{id:'CT-001',title:'Add configurable command execution timeout',category:'CLI Enhancement',status:'Needs review',difficulty:'Medium',score:92,description:'Allow commands to define a configurable execution timeout while preserving existing invocation behavior.',requirements:['Add a configurable timeout option','Preserve existing command behavior when unset','Raise a clear timeout error'],expected_behavior:'Commands complete normally when no timeout is configured and stop predictably when the configured deadline is exceeded.',relevant_source_files:['src/click/core.py'],novelty_rationale:'Prototype example only; verify against the repository before approval.',test_scenarios:['No timeout configured','Command completes before deadline','Command exceeds deadline']},
{id:'CT-002',title:'Support grouped environment variable aliases',category:'Parameter Handling',status:'Approved',difficulty:'Medium',score:96,description:'Allow a parameter to resolve a prioritized list of environment variable names.',requirements:['Accept multiple environment variable names','Use the first available value','Keep current single-name behavior'],expected_behavior:'Parameter values resolve using the first configured environment variable that is present.',relevant_source_files:['src/click/core.py'],novelty_rationale:'Prototype example only; verify against the repository before approval.',test_scenarios:['First alias exists','Later alias exists','No alias exists']},
{id:'CT-003',title:'Add structured output for command metadata',category:'Developer Experience',status:'Needs review',difficulty:'Hard',score:84,description:'Expose command metadata through a stable structured representation for tooling.',requirements:['Expose command metadata','Keep output deterministic','Cover nested commands'],expected_behavior:'Tooling can retrieve stable structured metadata for commands.',relevant_source_files:['src/click/core.py'],novelty_rationale:'Prototype example only; verify against the repository before approval.',test_scenarios:['Single command metadata','Nested command metadata','Stable serialization']},
{id:'CT-004',title:'Allow custom prompt cancellation handlers',category:'Prompting',status:'Draft',difficulty:'Easy',score:88,description:'Provide a predictable hook when an interactive prompt is cancelled by the user.',requirements:['Expose cancellation hook','Keep default cancellation behavior','Test custom handler'],expected_behavior:'Applications can provide a handler for prompt cancellation.',relevant_source_files:['src/click/termui.py'],novelty_rationale:'Prototype example only; verify against the repository before approval.',test_scenarios:['Default cancellation','Custom handler','Handler exception']},
{id:'CT-005',title:'Add context-aware option grouping',category:'CLI Enhancement',status:'Approved',difficulty:'Hard',score:94,description:'Support logical option groups while retaining current parsing and help output defaults.',requirements:['Define logical option groups','Preserve parsing defaults','Render grouped help'],expected_behavior:'Options can be grouped logically without changing existing defaults.',relevant_source_files:['src/click/core.py'],novelty_rationale:'Prototype example only; verify against the repository before approval.',test_scenarios:['One group','Multiple groups','Ungrouped options']}
];

function asText(v){if(v===null||v===undefined||v==='')return 'Not provided';if(typeof v==='string'||typeof v==='number'||typeof v==='boolean')return String(v);return JSON.stringify(v,null,2)}
function pick(obj,keys,fallback){for(const k of keys){if(obj?.[k]!==undefined&&obj?.[k]!==null)return obj[k]}return fallback}
function ListBlock({title,items,icon:Icon}){const list=Array.isArray(items)?items:(items?[items]:[]);return <div className="detail-section"><h3>{Icon&&<Icon size={15}/>} {title}</h3>{list.length?<ul>{list.map((x,i)=><li key={i}>{typeof x==='object'?asText(x):String(x)}</li>)}</ul>:<p className="muted">Not provided by backend.</p>}</div>}
function Dashboard({ user, onLogout }) {
 const[page,setPage]=useState('Overview'),[tasks,setTasks]=useState(demoTasks),[repo,setRepo]=useState('pallets/click'),[busy,setBusy]=useState(false),[msg,setMsg]=useState(''),[search,setSearch]=useState(''),[filter,setFilter]=useState('All'),[detail,setDetail]=useState(null),[source,setSource]=useState('Demo data');
 const api='https://codetask-ai.onrender.com/api/v1/tasks/generate';
 async function generate(){setBusy(true);setMsg('');try{const r=await fetch(api,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({repository:repo})});if(!r.ok)throw Error(`Backend HTTP ${r.status}`);const data=await r.json();const arr=data.tasks||data.data?.tasks||data.result?.tasks;if(!Array.isArray(arr)||!arr.length)throw Error('The response did not contain a tasks array');setTasks(arr.map((t,i)=>({...t,_id:t.id||t.task_id||`CT-${String(i+1).padStart(3,'0')}`,title:t.title||t.name||`Generated task ${i+1}`,category:t.category||t.type||'Feature task',status:t.status||'Needs review',difficulty:t.difficulty||t.complexity||'Medium',score:t.quality_validation?.score??t.quality_score??t.score??90})));setSource('Live FastAPI response');setMsg(`Successfully received ${arr.length} task(s) from your FastAPI backend.`);}catch(e){setSource('Demo data');setMsg(`Backend connection/response issue: ${e.message}. Sample tasks remain visible.`);}finally{setBusy(false);setPage('Generated Tasks')}}

function exportTasks() {
  if (source !== 'Live FastAPI response') {
    setMsg('Please generate tasks from the backend before exporting.');
    return;
  }

  if (!Array.isArray(tasks) || tasks.length === 0) {
    setMsg('No tasks available to export.');
    return;
  }

  const exportData = {
    repository: repo,
    source: 'Live FastAPI response',
    total_tasks: tasks.length,
    exported_at: new Date().toISOString(),
    tasks: tasks
  };

  const blob = new Blob(
    [JSON.stringify(exportData, null, 2)],
    { type: 'application/json' }
  );

  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');

  link.href = url;
  link.download = 'codetask-ai-live-tasks.json';
  link.click();

  URL.revokeObjectURL(url);
  setMsg('Live tasks exported successfully!');
}

 const stats=[['Tasks generated',tasks.length,'Current task list',ListChecks],['Quality average',`${Math.round(tasks.reduce((a,t)=>a+(Number(t.score)||0),0)/Math.max(tasks.length,1))}%`,'Across displayed tasks',ShieldCheck],['Approved tasks',tasks.filter(t=>t.status==='Approved').length,'Ready for review',CircleCheck],['Needs review',tasks.filter(t=>t.status!=='Approved').length,'Manual review may be needed',Clock3]];
 const visible=tasks.filter(t=>(filter==='All'||t.status===filter)&&`${t.title} ${t._id||t.id} ${t.category}`.toLowerCase().includes(search.toLowerCase()));
 return <div className="app"><aside className="side"><div className="logo"><span><Sparkles/></span><div><b>CodeTask<span>AI</span></b><small>CODING TASK FACTORY</small></div></div><div className="workspace"><b>C</b><div>Click Repository<small>Hackathon workspace</small></div></div><label>WORKSPACE</label>{[['Overview',LayoutDashboard],['Repositories',GitBranch],['Generated Tasks',ListChecks],['Quality Review',ShieldCheck]].map(([n,I])=><button key={n} className={page===n?'active':''} onClick={()=>setPage(n)}><I size={17}/>{n}{n==='Generated Tasks'&&<em>{tasks.length}</em>}</button>)}<label>PREFERENCES</label><button onClick={()=>setMsg('Settings will be added in a future iteration.')}><Settings size={17}/>Settings</button><div className="bottom"><div className="tip"><Zap/><b>Build better tasks</b><p>Turn repository context into realistic feature challenges.</p></div><div className="user"><i>SM</i><div>Workspace Admin<small>Prototype edition</small></div></div></div></aside>
 <main><header><div className="crumb">Workspace <span>/</span> {page}</div><div className="right"><small>â— Backend <b>{source==='Demo data'?'Demo':'Connected'}</b></small><Bell size={18}/><i>SM</i></div></header><section className="content"><div className="welcome"><div><small className="eyebrow">â— AI-POWERED TASK GENERATION</small><h1>{page==='Overview'?'Your coding task factory':page}</h1><p>Understand repositories, generate meaningful coding tasks, and validate quality in one place.</p></div><button className="primary" onClick={generate} disabled={busy}><Sparkles size={16}/>{busy?'Generating...':'Generate 5 tasks'}</button></div>{msg&&<div className="message"><AlertTriangle size={16}/>{msg}<button onClick={()=>setMsg('')}>Ã—</button></div>}
 {page==='Overview'&&<><div className="stats">{stats.map(([n,v,s,I])=><article key={n}><div>{n}<I size={17}/></div><strong>{v}</strong><small>{s}</small></article>)}</div><div className="columns"><section className="panel"><div className="panelhead"><div><h2>Connected repository</h2><p>Source repository for task generation</p></div><span className="green">â— Local context</span></div><div className="repo"><Github size={25}/><div><b>{repo}</b><small>Python Â· Click 8.5.1</small></div><button onClick={()=>setPage('Repositories')}>Manage â†—</button></div><div className="metadata"><div><small>BASE COMMIT</small><b>cf19179e8e2f...b12b6fb1</b></div><div><small>BRANCH</small><b>main</b></div><div><small>TEST FRAMEWORK</small><b>pytest</b></div></div></section><section className="panel"><div className="panelhead"><div><h2>Task factory pipeline</h2><p>From repository to validated package</p></div><span className="purple">4 stages</span></div>{[['01','Repository analysis','Understand source code & tests','Complete'],['02','AI task generation','Create distinct feature tasks','Complete'],['03','Quality & novelty review','Check overlap and task quality','In review'],['04','Harbor package validation','Build and validate runnable tasks','Pending']].map(x=><div className="stage" key={x[0]}><i>{x[0]}</i><div><b>{x[1]}</b><small>{x[2]}</small></div><em>{x[3]}</em></div>)}</section></div></>}
 {page==='Repositories'&&<section className="panel"><h2>Repository connection</h2><p>Repository used by the task factory.</p><label className="field">GitHub repository</label><div className="repo-input"><Github/><input value={repo} onChange={e=>setRepo(e.target.value)}/><button onClick={()=>setMsg('Repository saved for this session.')}>Save repository</button></div></section>}
 {(page==='Generated Tasks'||page==='Quality Review')&&<section className="panel"><div className="panelhead"><div><h2>{page==='Quality Review'?'Quality review queue':'Generated coding tasks'}</h2><p>Click any task to inspect its complete backend data.</p></div><button className="secondary" onClick={exportTasks}><Download size={15}/> Export JSON</button></div><div className="filters"><div><Search size={15}/><input placeholder="Search tasks..." value={search} onChange={e=>setSearch(e.target.value)}/></div><select value={filter} onChange={e=>setFilter(e.target.value)}><option>All</option><option>Approved</option><option>Needs review</option><option>Draft</option></select></div>{visible.map((t,i)=><button className="task" key={t._id||t.id||i} onClick={()=>setDetail(t)}><FileCode2/><div><b>{t.title}</b><small>{t._id||t.id||`Task ${i+1}`} Â· {t.category}</small></div><span>{t.difficulty}</span><strong>{t.score}%<small>quality</small></strong><em className={t.status==='Approved'?'ok':''}>{t.status}</em><ArrowUpRight size={15}/></button>)}{!visible.length&&<p>No tasks found.</p>}</section>}
 <footer>CodeTask AI Â· Hackathon prototype Â· Coding Task Factory</footer></section></main>
 {detail&&<div className="overlay" onClick={()=>setDetail(null)}><div className="modal detail-modal" onClick={e=>e.stopPropagation()}><button className="close" onClick={()=>setDetail(null)}>Ã—</button><small className="modal-kicker">TASK DETAILS Â· {detail._id||detail.id||'TASK'}</small><h2>{detail.title}</h2><p className="description">{asText(pick(detail,['description','task_description'],null))}</p><div className="detail-metrics"><div><small>CATEGORY</small><b>{asText(detail.category)}</b></div><div><small>DIFFICULTY</small><b>{asText(detail.difficulty)}</b></div><div><small>QUALITY SCORE</small><b>{asText(detail.score)}%</b></div><div><small>STATUS</small><b>{asText(detail.status)}</b></div></div>
 <div className="detail-scroll"><ListBlock title="Requirements" items={pick(detail,['requirements','acceptance_criteria'],[])} icon={ClipboardList}/><ListBlock title="Expected behavior" items={pick(detail,['expected_behavior','expected_result'],[])} icon={Target}/><ListBlock title="Relevant source files" items={pick(detail,['relevant_source_files','source_files'],[])} icon={Code2}/><ListBlock title="Novelty rationale" items={pick(detail,['novelty_rationale','novelty'],[])} icon={Sparkles}/><ListBlock title="Overlap risks" items={pick(detail,['overlap_risks'],[])} icon={AlertTriangle}/><ListBlock title="Test scenarios" items={pick(detail,['test_scenarios','tests'],[])} icon={FlaskConical}/><div className="detail-section"><h3>Quality validation</h3><pre>{asText(detail.quality_validation||detail.validation||'Not provided by backend.')}</pre></div><div className="detail-section"><h3>Complete raw task data</h3><pre>{JSON.stringify(detail,null,2)}</pre></div></div><button className="primary modal-action" onClick={()=>{setDetail(null);setMsg('Task detail review completed in prototype.')}}>Close task details <ChevronRight size={15}/></button></div></div>}</div>
}
function App() {
  const [session, setSession] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let mounted = true;

    supabase.auth.getSession().then(({ data }) => {
      if (mounted) {
        setSession(data?.session ?? null);
        setLoading(false);
      }
    });

    const { data: { subscription } } = supabase.auth.onAuthStateChange(
      (_event, newSession) => {
        setSession(newSession);
      }
    );

    return () => {
      mounted = false;
      subscription.unsubscribe();
    };
  }, []);

  async function handleLogout() {
    const { error } = await supabase.auth.signOut();
    if (error) alert(error.message);
  }

  if (loading) {
    return <div className="auth-loading">Loading CodeTask AI...</div>;
  }

  if (!session) return <AuthPage />;

  return <Dashboard user={session.user} onLogout={handleLogout} />;
}

export default App;
