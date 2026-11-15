import { useCallback, useEffect, useRef, useState } from 'react';
import { Link } from 'react-router-dom';
import { ExternalLink, FileText, Loader2, Trash2 } from 'lucide-react';
import { toast } from 'sonner';

import { CorpusSource, Coverage, errorText, fetchCoverage } from '@/lib/curriculum';
import { CorpusMetadata, CorpusPreview, CorpusImportResult, deleteCorpusSource, getCorpusSource, importCorpus, previewCorpus, readPdf } from '@/lib/corpus';

const EMPTY_FORM: CorpusMetadata = {
  title:'',faculty:'',programme:'',programme_type:'minor',curriculum_year:'2025-26',
  source_url:'',source_type:'pdf',notes:'',content_kind:'curated',
};

type LastImport = CorpusImportResult & { metadata: CorpusMetadata };

const CorpusPage = () => {
  const [coverage,setCoverage]=useState<Coverage|null>(null);
  const [loading,setLoading]=useState(true);
  const [form,setForm]=useState<CorpusMetadata>({...EMPTY_FORM});
  const [mode,setMode]=useState<'text'|'pdf'>('text');
  const [text,setText]=useState('');
  const [file,setFile]=useState<File|null>(null);
  const [firstPage,setFirstPage]=useState(1);
  const [lastPage,setLastPage]=useState('');
  const [preview,setPreview]=useState<CorpusPreview|null>(null);
  const [confirmed,setConfirmed]=useState(false);
  const [busy,setBusy]=useState(false);
  const [editingId,setEditingId]=useState<number|null>(null);
  const [revision,setRevision]=useState<string|null>(null);
  const [readOnly,setReadOnly]=useState(false);
  const [lastImport,setLastImport]=useState<LastImport|null>(null);
  const [error,setError]=useState('');
  const editor=useRef<HTMLDivElement|null>(null);
  const fileInput=useRef<HTMLInputElement|null>(null);

  const load=useCallback(async()=>{
    setLoading(true);
    try { setCoverage(await fetchCoverage()); }
    catch(caught) { toast.error(errorText(caught)); }
    finally { setLoading(false); }
  },[]);
  useEffect(()=>{void load();},[load]);

  const clearEditor=()=>{
    setForm({...EMPTY_FORM});setText('');setFile(null);setMode('text');setFirstPage(1);setLastPage('');
    setPreview(null);setConfirmed(false);setEditingId(null);setRevision(null);setReadOnly(false);setError('');
    if(fileInput.current)fileInput.current.value='';
  };
  const changeField=(key:keyof CorpusMetadata,value:string)=>{
    setForm(current=>({...current,[key]:value}));setConfirmed(false);setError('');
  };
  const invalidatePreview=()=>{setPreview(null);setConfirmed(false);setError('');};

  const handlePreview=async()=>{
    setBusy(true);setError('');setConfirmed(false);setPreview(null);
    try {
      if(mode==='pdf'&&!file)throw new Error('Choose a PDF first.');
      const result=await previewCorpus(mode==='text'?{input_type:'text',text}:{
        input_type:'pdf',file_base64:await readPdf(file!),first_page:firstPage,last_page:lastPage?Number(lastPage):null,
      });
      setPreview(result);
      if(mode==='pdf')setForm(current=>({...current,source_type:'pdf',content_kind:'verbatim'}));
    } catch(caught){setError(errorText(caught));}
    finally{setBusy(false);}
  };

  const handleSave=async()=>{
    if(!preview||!confirmed)return;
    if(!form.title.trim()||!form.programme.trim()||!form.faculty.trim()||!form.source_url.trim()){
      setError('Title, programme, faculty and official source URL are required.');return;
    }
    setBusy(true);setError('');
    try{
      const result=await importCorpus({metadata:form,passages:preview.passages,confirmed,
        source_id:editingId,expected_revision:revision,file_sha256:preview.file_sha256||null});
      setLastImport({...result,metadata:{...form}});
      clearEditor();await load();
      toast.success(result.status==='unchanged'?'Already imported — no duplicate passages added.':`${result.passage_count} passage${result.passage_count===1?'':'s'} saved and ready for retrieval.`);
    }catch(caught){setError(errorText(caught));}
    finally{setBusy(false);}
  };

  const openSource=async(source:CorpusSource)=>{
    setBusy(true);setError('');
    try{
      const result=await getCorpusSource(source.id);
      setForm(result.metadata);setText(result.passages.map(p=>p.content).join('\n\n'));
      setPreview({passages:result.passages,file_sha256:result.file_sha256,warnings:[]});
      setEditingId(source.id);setRevision(result.revision);setReadOnly(!result.editable);setMode('text');setFile(null);setConfirmed(false);
      editor.current?.scrollIntoView({behavior:'smooth',block:'start'});
    }catch(caught){setError(errorText(caught));}
    finally{setBusy(false);}
  };

  const handleDelete=async(source:CorpusSource)=>{
    if(!window.confirm(`Delete "${source.title}" and all its passages? Related cached answers will also be removed.`))return;
    setBusy(true);setError('');
    try{
      const current=await getCorpusSource(source.id);
      await deleteCorpusSource(source.id,current.revision);
      if(editingId===source.id)clearEditor();
      if(lastImport?.source_id===source.id)setLastImport(null);
      await load();toast.success('Source and passages removed.');
    }catch(caught){setError(errorText(caught));}
    finally{setBusy(false);}
  };

  const field=(label:string,key:keyof CorpusMetadata,placeholder='',options?:string[])=>(
    <label className="block" key={key}>
      <span className="mb-1 block text-[13px] text-[#4A5468]">{label}</span>
      {options?<select aria-label={label} value={form[key]} onChange={e=>changeField(key,e.target.value)} className="min-h-[38px] w-full rounded border border-[#C4BDAD] bg-white px-2 text-[14px]">
        {options.map(option=><option key={option} value={option}>{option}</option>)}
      </select>:<input aria-label={label} value={form[key]} onChange={e=>changeField(key,e.target.value)} placeholder={placeholder} className="min-h-[38px] w-full rounded border border-[#C4BDAD] bg-white px-2 text-[14px]"/>}
    </label>
  );

  return <main className="mx-auto max-w-[1200px] px-4 py-8 md:px-10">
    <div className="mb-6">
      <h1 className="font-display text-[28px] font-semibold">Corpus curator</h1>
      <p className="mt-1 max-w-[80ch] text-[15px] text-[#4A5468]">Add an official source and its actual text. Preview the passages, check the programme and year, then import them for Ask.</p>
      <p className="mt-2 text-[13px] text-[#4A5468]">Local team workspace. Importing does not use the model API. New sources are preserved when the app restarts.</p>
    </div>

    {lastImport&&<div role="status" className="mb-5 rounded border border-[#1F6F5C] bg-[#EEF5EC] px-4 py-3 text-[14px]">
      <p className="font-medium">{lastImport.passage_count} passage{lastImport.passage_count===1?'':'s'} ready for retrieval · {lastImport.metadata.programme} · {lastImport.metadata.curriculum_year}</p>
      <p className="mt-1">Open Ask to try the new source. Live synthesis needs your configured model API; no preloaded answer is created by this import.</p>
      <Link className="mt-2 inline-block font-medium text-[#1B3A6B] underline" to="/ask" state={{question:`What are the requirements for ${lastImport.metadata.programme}${['major','minor'].includes(lastImport.metadata.programme_type)?` ${lastImport.metadata.programme_type}`:''}?`,curriculumYear:lastImport.metadata.curriculum_year}}>Ask about this programme →</Link>
    </div>}

    <div className="grid grid-cols-1 items-start gap-6 lg:grid-cols-[1fr_1fr]">
      <section ref={editor} className="paper-card min-w-0 px-4 py-4">
        <div className="mb-3 flex items-center justify-between gap-2">
          <h2 className="text-[16px] font-semibold">{editingId?(readOnly?'Inspect bundled source':'Edit imported source'):'Import a source'}</h2>
          {editingId&&<button type="button" onClick={clearEditor} disabled={busy} className="text-[13px] text-[#1B3A6B] underline">New source</button>}
        </div>
        {readOnly&&<p className="mb-3 rounded bg-[#F4F1EA] px-3 py-2 text-[13px]">Bundled examples are read-only here. You can inspect their passages or add a separate source.</p>}
        <fieldset disabled={busy||readOnly} className="space-y-3 disabled:opacity-70">
          {field('Official title','title','Computer Science minor — 2025-26')}
          <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
            {field('Programme','programme','Computer Science')}
            {field('Faculty / department','faculty','School of Computing and Data Science')}
            {field('Programme type','programme_type','',['major','minor','course','policy'])}
            {field('Curriculum year','curriculum_year','2025-26')}
            {field('Source type','source_type','',['handbook page','pdf','syllabus'])}
            {field('Text format','content_kind','',['curated','verbatim'])}
          </div>
          {field('Official source URL','source_url','https://…hku.hk/…')}
          <p className="text-[12px] text-[#4A5468]">The URL is a citation link. It is not downloaded automatically; paste the relevant text or select its PDF below. Curated means notes/paraphrase; verbatim means copied or extracted text.</p>
          {field('Scope / curator note','notes','Admission cohort, applicable students, caveats…')}

          <div className="border-t border-[#DCD7CC] pt-3">
            <label className="mb-2 block text-[14px] font-medium" htmlFor="corpus-input-type">Add actual content</label>
            <select id="corpus-input-type" value={mode} onChange={e=>{setMode(e.target.value as 'text'|'pdf');invalidatePreview();}} className="mb-3 min-h-[38px] w-full rounded border border-[#C4BDAD] bg-white px-2 text-[14px]">
              <option value="text">Paste text / factual notes</option><option value="pdf">Upload PDF for extraction</option>
            </select>
            {mode==='text'?<label className="block text-[13px] text-[#4A5468]">Source text
              <textarea value={text} maxLength={80000} rows={8} onChange={e=>{setText(e.target.value);setForm(current=>({...current,content_kind:'curated'}));invalidatePreview();}} placeholder="Paste the relevant requirements, not just a URL. Include the actual credits, course codes and rules you want Ask to retrieve." className="mt-1 w-full resize-y rounded border border-[#C4BDAD] bg-white px-3 py-2 text-[14px]"/>
            </label>:<div className="space-y-3">
              <label className="block text-[13px] text-[#4A5468]">Official PDF (up to 5 MB)
                <input ref={fileInput} type="file" accept="application/pdf,.pdf" onChange={e=>{setFile(e.target.files?.[0]||null);invalidatePreview();}} className="mt-1 block w-full text-[13px]"/>
              </label>
              <div className="grid grid-cols-2 gap-3">
                <label className="text-[13px]">First PDF page<input type="number" min={1} max={60} value={firstPage} onChange={e=>{setFirstPage(Number(e.target.value)||1);invalidatePreview();}} className="mt-1 min-h-[38px] w-full rounded border border-[#C4BDAD] px-2"/></label>
                <label className="text-[13px]">Last PDF page<input type="number" min={firstPage} max={60} value={lastPage} placeholder="End (max 60)" onChange={e=>{setLastPage(e.target.value);invalidatePreview();}} className="mt-1 min-h-[38px] w-full rounded border border-[#C4BDAD] px-2"/></label>
              </div>
              <p className="text-[12px] text-[#4A5468]">Use viewer page numbers. Select only the relevant programme section. The PDF is processed temporarily; only extracted passages are stored. Scanned/image-only PDFs need OCR elsewhere.</p>
            </div>}
            <button type="button" onClick={()=>void handlePreview()} className="mt-3 inline-flex min-h-[38px] items-center gap-2 rounded border border-[#1B3A6B] px-3 text-[14px] text-[#1B3A6B] hover:bg-[#E7EEF7]">
              {busy?<Loader2 className="h-4 w-4 animate-spin"/>:<FileText className="h-4 w-4"/>}Preview passages
            </button>
          </div>
        </fieldset>

        {preview&&<div className="mt-4 border-t border-[#DCD7CC] pt-3">
          <h3 className="text-[14px] font-medium">{preview.passages.length} passage{preview.passages.length===1?'':'s'} to {readOnly?'inspect':'import'}{preview.page_count?` · PDF has ${preview.page_count} pages`:''}</h3>
          {preview.warnings.map(w=><p key={w} className="mt-2 text-[12px] text-[#8A5C14]">{w}</p>)}
          {!readOnly&&<p className="mt-2 text-[12px] text-[#4A5468]">Expand passages to review, correct or remove unrelated text. Edited text is marked as curated notes.</p>}
          <div className="mt-3 max-h-[360px] space-y-2 overflow-y-auto">
            {preview.passages.map((p,i)=><details key={`${p.section}-${i}`} className="rounded border border-[#DCD7CC] bg-[#FBFAF7] px-3 py-2">
              <summary className="cursor-pointer text-[13px]">{p.section} · {p.content.length} characters</summary>
              {readOnly?<p className="mt-2 whitespace-pre-wrap break-words text-[13px] leading-relaxed">{p.content}</p>:<>
                <textarea aria-label={`Passage text ${i+1}`} value={p.content} rows={7} maxLength={6000} disabled={busy}
                  onChange={e=>{const content=e.target.value;setPreview(current=>current?{...current,passages:current.passages.map((part,index)=>index===i?{...part,content}:part)}:null);setConfirmed(false);setForm(current=>({...current,content_kind:'curated'}));}}
                  className="mt-2 w-full resize-y rounded border border-[#C4BDAD] bg-white px-2 py-2 text-[13px] leading-relaxed"/>
                <button type="button" disabled={busy} onClick={()=>{setPreview(current=>current?{...current,passages:current.passages.filter((_,index)=>index!==i)}:null);setConfirmed(false);}}
                  className="mt-1 text-[12px] text-[#A3312A] underline">Remove passage</button>
              </>}
            </details>)}
          </div>
          {!readOnly&&<>
            <label className="mt-4 flex items-start gap-2 text-[13px]"><input type="checkbox" checked={confirmed} disabled={busy} onChange={e=>setConfirmed(e.target.checked)} className="mt-0.5 h-4 w-4 accent-[#1B3A6B]"/>I checked the original source, extracted passages, programme and curriculum year.</label>
            <button type="button" disabled={busy||!confirmed||preview.passages.length===0} onClick={()=>void handleSave()} className="mt-3 min-h-[40px] rounded bg-[#1B3A6B] px-4 text-[14px] font-medium text-white disabled:bg-[#C4BDAD]">{busy?'Saving…':editingId?'Save source and passages':'Import source and passages'}</button>
          </>}
        </div>}
        {error&&<p role="alert" className="mt-3 rounded border border-[#A3312A] bg-[#FBF0DC] px-3 py-2 text-[13px] text-[#A3312A]">{error}</p>}
      </section>

      <section className="min-w-0">
        <p className="label-caps mb-3">{loading?'Loading sources…':`${coverage?.sources.length||0} sources · ${coverage?.chunk_count||0} passages · ${coverage?.cached_count||0} cached answers`}</p>
        {!loading&&!coverage?.sources.length&&<p className="paper-card px-4 py-5 text-[14px]">No sources yet. Import the first document and its text.</p>}
        <div className="space-y-3">{coverage?.sources.map(source=><article key={source.id} className="paper-card px-4 py-3">
          <h2 className="text-[16px] font-semibold">{source.title}</h2>
          <p className="mt-1 text-[13px] text-[#4A5468]">{source.programme} · {source.programme_type} · {source.faculty}</p>
          <div className="mt-2 flex flex-wrap items-center gap-2 text-[12px]">
            <span className="rounded-full border border-[#C4BDAD] px-2 py-0.5">{source.curriculum_year}</span>
            <span>{source.passage_count||0} passages · {source.passage_count?'Ready for retrieval':'Metadata only'}</span>
            {source.is_demo&&<span className="text-[#B4741A]">DEMO</span>}
            {source.source_url&&<a href={source.source_url} target="_blank" rel="noreferrer" className="inline-flex items-center gap-1 text-[#1B3A6B] underline">open source<ExternalLink className="h-3 w-3"/></a>}
          </div>
          {(source.display_notes||source.notes)&&<details className="mt-2 text-[12px] text-[#4A5468]"><summary className="cursor-pointer">Scope and notes</summary><p className="mt-1 break-words">{source.display_notes||source.notes}</p></details>}
          <div className="mt-3 flex flex-wrap gap-2">
            <button type="button" disabled={busy} onClick={()=>void openSource(source)} className="min-h-[34px] rounded border border-[#C4BDAD] px-3 text-[13px]">{source.editable?'Edit / view passages':'View passages'}</button>
            {source.editable&&<button type="button" disabled={busy} onClick={()=>void handleDelete(source)} className="inline-flex min-h-[34px] items-center gap-1 rounded border border-[#A3312A] px-3 text-[13px] text-[#A3312A]"><Trash2 className="h-3.5 w-3.5"/>Delete</button>}
          </div>
        </article>)}</div>
      </section>
    </div>
  </main>;
};

export default CorpusPage;
