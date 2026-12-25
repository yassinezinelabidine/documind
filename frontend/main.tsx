import React, {useState,useRef,useEffect} from 'react'
import {createRoot} from 'react-dom/client'
import './style.css'

type Doc={id:string,name:string,passages:number}
type Hit={id:string,name:string,page:number,content:string,score:number}
type Turn={q:string,answer?:string,notice?:string,sources:Hit[],scope:string}
type Preview={id:string,name:string,page:number,content?:string}
const paths={
 book:'M3 4q6-1 9 2 3-3 9-2v15q-6-1-9 2-3-3-9-2z M12 6v15',
 plus:'M5 12h14M12 5v14', file:'M5 2h9l5 5v15H5z M14 2v6h5 M8 12h8M8 16h6',
 chat:'M21 12a9 9 0 1 0-17 4l-1 5 5-1a9 9 0 0 0 13-8z M8 10h8M8 14h5',
 up:'M12 20V4M5 11l7-7 7 7',close:'M5 5l14 14M19 5L5 19',
 lock:'M6 10h12v11H6z M8 10V7a4 4 0 0 1 8 0v3',menu:'M3 6h18M3 12h18M3 18h18',
 spark:'M10 3q0 9 9 9-9 0-9 9 0-9-9-9 9 0 9-9z M19 2v6M16 5h6',
 search:'M17 10a7 7 0 1 1-14 0 7 7 0 0 1 14 0z M15 15l6 6',
 eye:'M2 12q10-16 20 0-10 16-20 0z M15 12a3 3 0 1 1-6 0 3 3 0 0 1 6 0'
}
function Icon({i}:{i:keyof typeof paths}){return <svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden><path d={paths[i]}/></svg>}
async function api(path:string,body?:File|object){
 const r=await fetch(path,body?{method:'POST',headers:{'X-DocuMind':'local','Content-Type':body instanceof File?'application/pdf':'application/json'},body:body instanceof File?body:JSON.stringify(body)}:{})
 const data=await r.json()
 if(!r.ok)throw Error(typeof data.detail==='string'?data.detail:'Request failed. Check the PDF or question.')
 return data
}
function App(){
 const [docs,setDocs]=useState<Doc[]>([]), [scope,setScope]=useState(''), [menu,setMenu]=useState(false)
 const [turns,setTurns]=useState<Turn[]>([]),[question,setQuestion]=useState(''),[busy,setBusy]=useState(''),[error,setError]=useState('')
 const [preview,setPreview]=useState<Preview|null>(null), [ai,setAI]=useState(true)
 const [local,setLocal]=useState<{file:File,id:string}|null>(null)
 const urls=useRef(new Map<string,string>()), end=useRef<HTMLDivElement>(null), picker=useRef<HTMLInputElement>(null)
 const current=docs.find(d=>d.id===scope), url=preview&&urls.current.get(preview.id)
 const refresh=async()=>setDocs(await api('/library'))
 useEffect(()=>{refresh().catch(e=>setError(e.message))},[])
 useEffect(()=>{end.current?.scrollIntoView({block:'end'})},[turns,busy])
 function select(id:string){setScope(id);setMenu(false);setPreview(null);setError('')}
 async function choose(file:File){
  setError('');setBusy('Checking PDF…')
  try{
   if(file.size>10485760)throw Error('Select a PDF up to 10 MB.')
   const bytes=await file.arrayBuffer()
   if(new TextDecoder().decode(bytes.slice(0,5))!=='%PDF-')throw Error('Select a PDF file.')
   const id=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),b=>b.toString(16).padStart(2,'0')).join('')
   if(preview&&preview.id!==id)throw Error('This file differs from the cited PDF. Select the original file.')
   if(!urls.current.has(id))urls.current.set(id,URL.createObjectURL(new Blob([bytes],{type:'application/pdf'})))
   const existing=docs.find(d=>d.id===id)
   if(!preview)setLocal({file,id})
   if(existing&&!preview)setScope(id)
   setMenu(false)
   setPreview(preview?{...preview}:{id,name:file.name,page:1})
  }catch(e){setError((e as Error).message)}finally{setBusy('')}
 }
 async function save(){
  if(!local)return
  setBusy('Indexing passages locally…');setError('')
  try{
   await api('/library?name='+encodeURIComponent(local.file.name),local.file)
   await refresh();select(local.id);setLocal(null)
  }catch(e){setError((e as Error).message)}finally{setBusy('')}
 }
 async function send(q:string){
  q=q.trim();if(!q||busy||!docs.length)return
  setBusy(ai?'Reading sources and preparing an answer…':'Finding passages…');setQuestion('');setError('')
  const entry={q,scope:current?.name||'All documents',sources:[]}
  setTurns(t=>[...t,entry])
  try{
   const result=await api(ai?'/library/ask':'/library/search',{question:q,document_id:scope||null})
   setTurns(t=>[...t.slice(0,-1),{...entry,...(ai?result:{sources:result,notice:result.length?'Closest passages':'No matches'})}])
  }catch(e){setTurns(t=>t.slice(0,-1));setQuestion(q);setError((e as Error).message)}finally{setBusy('')}
 }
 const upload=()=>picker.current?.click()
 const close=()=>{if(local){URL.revokeObjectURL(urls.current.get(local.id)!);urls.current.delete(local.id);setLocal(null)}setPreview(null);setError('')}
 return <div className="layout">
 <input hidden type="file" accept=".pdf" ref={picker} onChange={e=>{const f=e.target.files?.[0];if(f)choose(f);e.target.value=''}}/>
 {menu&&<button className="shade" aria-label="Close menu" onClick={()=>setMenu(false)}/>}
 <aside className={menu?'open':''}>
 <div className="brand"><Icon i="book"/>DocuMind</div>
 <button className="add" disabled={!!busy} onClick={upload}><Icon i="plus"/>Add PDF</button>
 <h4>Library <span>{docs.length}</span></h4>
 <button className={!scope?'active':''} onClick={()=>select('')}><Icon i="book"/>All documents</button>
 {docs.map(d=><div className={'doc '+(scope===d.id?'active':'')} key={d.id}>
 <button title={d.name} onClick={()=>select(d.id)}><Icon i="file"/><span>{d.name}<small>{d.passages} passages</small></span></button>
 <button title={'Preview '+d.name} onClick={()=>{setPreview({...d,page:1});setMenu(false)}}><Icon i="eye"/></button></div>)}
 <footer><Icon i="lock"/>Local library<a href="/classic">Classic search ↗</a></footer>
 </aside>
 <main>
 <header><button className="mobile" aria-label="Documents" onClick={()=>setMenu(true)}><Icon i="menu"/></button>
 <span>{current?.name||'All documents'}</span>
 <button disabled={!!busy} onClick={()=>{setQuestion('');setTurns([]);setError('')}}><Icon i="chat"/>New chat</button></header>
 <div className="scroll"><div className="column">
 {!turns.length?<div className="intro">
 <img alt="" src="/assets/books.svg"/>
 <h1>Ask your documents</h1>
 <p>{docs.length?'Ask in your language and check the passages behind each answer.':'Add a PDF to start asking questions about your documents.'}</p>
 {docs.length?<div className="ideas">{['What are the main points?','What skills are mentioned?','Quels sont les projets cités ?'].map(q=><button disabled={!!busy} key={q} onClick={()=>send(q)}>{q}</button>)}</div>:<button className="primary" onClick={upload}>Choose PDF</button>}
 </div>:turns.map((t,i)=><article key={i}><small className="scope">{t.scope}</small><div className="bubble" dir="auto">{t.q}</div>
 {(t.answer||t.notice)&&<><b><Icon i={t.answer?'spark':'search'}/>DocuMind</b><p dir="auto">{t.answer||t.notice}</p></>}
 {t.sources.map((s,j)=><button key={j} className="cite" onClick={()=>setPreview(s)}><strong><Icon i="file"/>{s.name} · Page {s.page} ↗</strong><span dir="auto">{s.content}</span></button>)}</article>)}
 {busy&&<p role="status">{busy}</p>}<div ref={end}/></div></div>
 <div className="bottom column">
 {error&&!preview&&<p role="alert">{error}</p>}
 <form onSubmit={e=>{e.preventDefault();send(question)}}>
 <textarea rows={2} dir="auto" placeholder="Ask a question about your PDFs…" aria-label="Question" value={question} disabled={!!busy} maxLength={500} onChange={e=>setQuestion(e.target.value)} onKeyDown={e=>{if(e.key==='Enter'&&!e.shiftKey&&!e.nativeEvent.isComposing){e.preventDefault();send(question)}}}/>
 <div className="controls"><button type="button" aria-pressed={ai} onClick={()=>setAI(true)}><Icon i="spark"/>Ask AI</button><button type="button" aria-pressed={!ai} onClick={()=>setAI(false)}><Icon i="search"/>Search</button><button className="send" aria-label="Send" disabled={!question.trim()||!!busy||!docs.length}><Icon i="up"/></button></div>
 </form><small>Each question uses the selected documents. Check answers against the sources.</small></div>
 </main>
 {preview&&<dialog open aria-label="Document preview"><header><span>{preview.name} · Page {preview.page}</span><button disabled={!!busy} aria-label="Close preview" onClick={close}><Icon i="close"/></button></header>
 {preview.content&&<blockquote dir="auto">{preview.content}</blockquote>}
 {url?<iframe title="PDF preview" src={url+'#page='+preview.page}/>:<section>The original PDF stays on your computer. Select it to preview this page.<button className="primary" disabled={!!busy} onClick={upload}>Open original PDF</button></section>}
 {error&&<p role="alert">{error}</p>}
 {local&&<section>{docs.some(d=>d.id===local.id)?'Already saved. Re-index to replace the passages for this PDF.':'Save the filename, extracted text and embeddings locally. The original PDF stays in this tab.'}
 <button className="primary" disabled={!!busy} onClick={save}>{busy||(docs.some(d=>d.id===local.id)?'Re-index PDF':'Save to library')}</button></section>}
 {url&&<a href={url+'#page='+preview.page} target="_blank" rel="noopener">Open PDF in a new tab ↗</a>}
 </dialog>}
 </div>
}
createRoot(document.getElementById('root')!).render(<App/>)
