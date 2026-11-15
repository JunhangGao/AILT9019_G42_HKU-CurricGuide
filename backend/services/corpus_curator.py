"""Curator extraction and atomic source/passage management for the local app."""
import base64
import binascii
import hashlib
import json
import re
from datetime import datetime, timezone

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from models.cached_answers import Cached_answers
from models.curriculum_sources import Curriculum_sources
from models.curriculum_chunks import Curriculum_chunks
from schemas.corpus import CorpusPreviewRequest, CorpusSaveRequest

CURATOR_PREFIX = 'Curator import: '


class CuratorError(ValueError):
    def __init__(self, message, status_code=400):
        super().__init__(message)
        self.status_code = status_code


def is_bundled(source):
    return (source.notes or '').startswith('Corpus bundle: ') or bool(source.is_demo)


def curator_details(source):
    notes = source.notes or ''
    if notes.startswith(CURATOR_PREFIX):
        try:
            parsed = json.loads(notes[len(CURATOR_PREFIX):])
            if isinstance(parsed,dict):
                return parsed
        except (ValueError, TypeError):
            pass
    return {'user_note': notes, 'content_kind': 'curated'}


def split_text(text, label):
    text = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f]', '', text).replace('\r\n','\n').replace('\r','\n').strip()
    chunks = []
    while text:
        end = min(1600,len(text))
        if end < len(text):
            boundary = max(text.rfind('\n',0,end), text.rfind(' ',0,end))
            if boundary >= 800:
                end = boundary
        block = text[:end].strip()
        text = text[end:].lstrip()
        if len(block) >= 10:
            chunks.append({'section':f'{label} — part {len(chunks)+1}', 'content':block, 'keywords':''})
    return chunks


def preview_content(request: CorpusPreviewRequest):
    warnings = ['Check the original document, selected pages, programme and admission/teaching year. Extraction does not verify curriculum rules.']
    if request.input_type == 'text':
        passages = split_text(request.text,'Pasted text')
        sha = hashlib.sha256(request.text.encode()).hexdigest()
        pages = None
    else:
        try:
            data = base64.b64decode(request.file_base64,validate=True)
        except (binascii.Error, ValueError):
            raise CuratorError('Invalid PDF data. Select the PDF again.') from None
        if len(data) > 5*1024*1024:
            raise CuratorError('PDF must be at most 5 MB.',413)
        if not data.startswith(b'%PDF-'):
            raise CuratorError('The selected file is not a PDF.')
        import pymupdf
        try:
            doc = pymupdf.open(stream=data,filetype='pdf')
        except Exception:
            raise CuratorError('The PDF could not be opened. Use a readable, unencrypted PDF.') from None
        with doc:
            if doc.needs_pass:
                raise CuratorError('Password-protected PDFs are not supported. Use an unlocked copy.')
            pages = len(doc)
            last = request.last_page or min(pages,60)
            if request.first_page > pages or last > pages:
                raise CuratorError(f'Page range exceeds the PDF length ({pages} pages).')
            if request.last_page is None and pages > 60:
                warnings.append('Only the first 60 PDF pages were selected. Specify a smaller relevant range.')
            passages = []
            total = 0
            for i in range(request.first_page-1,last):
                page_text = doc[i].get_text('text',sort=True)
                total += len(page_text)
                if total > 80000:
                    raise CuratorError('Selected pages contain too much text. Choose a smaller page range.')
                passages.extend(split_text(page_text,f'PDF page {i+1}'))
            sha = hashlib.sha256(data).hexdigest()
        warnings.append('PDF page numbers refer to viewer pages, not necessarily printed page numbers. Scanned PDFs need OCR before import.')
    if not passages:
        raise CuratorError('No readable passages found. Paste text or choose PDF pages with selectable text; OCR is not included.')
    if len(passages)>100:
        raise CuratorError('Too many passages. Choose fewer pages or shorter text.')
    return {'passages':passages, 'file_sha256':sha, 'page_count':pages, 'warnings':warnings}


def _revision(source, passages):
    payload = {'source':{k:getattr(source,k) for k in ['id','title','faculty','programme','programme_type','curriculum_year','source_url','source_type','notes']},'passages':passages}
    return hashlib.sha256(json.dumps(payload,ensure_ascii=False,sort_keys=True).encode()).hexdigest()


async def get_source(db: AsyncSession, source_id):
    source = await db.get(Curriculum_sources,source_id)
    if not source:
        raise CuratorError('Source no longer exists. Refresh the corpus.',404)
    rows = list((await db.scalars(select(Curriculum_chunks).where(Curriculum_chunks.source_id==source_id).order_by(Curriculum_chunks.id))).all())
    passages = [{'section':r.section or f'Passage {r.id}','content':r.content,'keywords':r.keywords or ''} for r in rows]
    details = curator_details(source)
    metadata = {k:getattr(source,k) or '' for k in ['title','faculty','programme','programme_type','curriculum_year','source_url','source_type']}
    metadata.update(notes=details.get('user_note',''),content_kind=details.get('content_kind','curated'))
    return {'source_id':source.id,'metadata':metadata,'passages':passages,'editable':not is_bundled(source),'revision':_revision(source,passages),'file_sha256':details.get('file_sha256')}


async def invalidate_source_caches(db, sources):
    """Remove references to changed source identities; preserve unrelated caches."""
    identities = {(s.source_url,s.curriculum_year) for s in sources}
    titles = {(s.title,s.curriculum_year) for s in sources}
    years = {s.curriculum_year for s in sources}
    if not years:
        return 0
    rows = list((await db.scalars(select(Cached_answers).where(Cached_answers.curriculum_year.in_(years)))).all())
    removed = 0
    for row in rows:
        try:
            citations = json.loads(row.citations or '[]')
            affected = not isinstance(citations,list) or any(
                not isinstance(c,dict) or (c.get('source_url'),c.get('curriculum_year')) in identities
                or (c.get('source_title'),c.get('curriculum_year')) in titles for c in citations)
        except (ValueError,TypeError):
            affected = True
        if affected:
            await db.delete(row)
            removed += 1
    return removed


async def save_source(db: AsyncSession, request: CorpusSaveRequest):
    """Caller commits or rolls back this whole DB phase."""
    metadata = request.metadata.model_dump(exclude={'notes','content_kind'})
    passages = [p.model_dump() for p in request.passages]
    digest_payload = {'metadata':request.metadata.model_dump(),'passages':passages,'file_sha256':request.file_sha256}
    digest = hashlib.sha256(json.dumps(digest_payload,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
    existing = None
    if request.source_id is not None:
        existing = await db.get(Curriculum_sources,request.source_id)
        current = await get_source(db,request.source_id)
        if not current['editable']:
            raise CuratorError('Bundled sample sources are read-only here. Add your own source instead.',409)
        if current['revision'] != request.expected_revision:
            raise CuratorError('This source changed since you opened it. Reload before saving.',409)
    matches = list((await db.scalars(select(Curriculum_sources).where(
        Curriculum_sources.source_url==request.metadata.source_url,
        Curriculum_sources.curriculum_year==request.metadata.curriculum_year,
        Curriculum_sources.programme==request.metadata.programme,
        Curriculum_sources.programme_type==request.metadata.programme_type))).all())
    for match in matches:
        if existing is not None and match.id==existing.id:
            continue
        if request.source_id is None and curator_details(match).get('import_digest')==digest:
            return {'source_id':match.id,'passage_count':len(passages),'status':'unchanged','invalidated_cached_answers':0}
        raise CuratorError('This source/programme/year is already registered. Open its Edit action to replace passages.',409)
    invalidated = 0
    if existing is not None:
        invalidated = await invalidate_source_caches(db,[existing])
        await db.execute(delete(Curriculum_chunks).where(Curriculum_chunks.source_id==existing.id))
        for key,value in metadata.items():
            setattr(existing,key,value)
        source = existing
    else:
        source = Curriculum_sources(**metadata,is_demo=False)
        db.add(source)
    source.notes = CURATOR_PREFIX+json.dumps({'user_note':request.metadata.notes,'content_kind':request.metadata.content_kind,
        'file_sha256':request.file_sha256,'import_digest':digest,'imported_at':datetime.now(timezone.utc).isoformat()},ensure_ascii=False)
    await db.flush()
    for passage in passages:
        db.add(Curriculum_chunks(source_id=source.id,curriculum_year=source.curriculum_year,faculty=source.faculty,
               programme=source.programme,programme_type=source.programme_type,**passage))
    await db.flush()
    return {'source_id':source.id,'passage_count':len(passages),'status':'updated' if existing else 'imported','invalidated_cached_answers':invalidated}


async def delete_source(db: AsyncSession, source_id, revision):
    current = await get_source(db,source_id)
    if not current['editable']:
        raise CuratorError('Bundled sample sources are read-only here.',409)
    if revision != current['revision']:
        raise CuratorError('This source changed. Refresh before deleting.',409)
    source = await db.get(Curriculum_sources,source_id)
    invalidated = await invalidate_source_caches(db,[source])
    await db.execute(delete(Curriculum_chunks).where(Curriculum_chunks.source_id==source_id))
    await db.delete(source)
    return {'deleted':True,'source_id':source_id,'invalidated_cached_answers':invalidated}
