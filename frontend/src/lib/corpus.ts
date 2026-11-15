import { client } from '@/lib/api';

export interface CorpusMetadata {
  title: string;
  faculty: string;
  programme: string;
  programme_type: 'major' | 'minor' | 'course' | 'policy';
  curriculum_year: string;
  source_url: string;
  source_type: 'handbook page' | 'pdf' | 'syllabus';
  notes: string;
  content_kind: 'verbatim' | 'curated';
}

export interface CorpusPassage { section: string; content: string; keywords: string }
export interface CorpusPreview { passages: CorpusPassage[]; file_sha256?: string | null; page_count?: number | null; warnings: string[] }
export interface CorpusDetail {
  source_id: number; metadata: CorpusMetadata; passages: CorpusPassage[];
  editable: boolean; revision: string; file_sha256?: string | null;
}
export interface CorpusImportResult { source_id: number; passage_count: number; status: 'imported' | 'updated' | 'unchanged'; invalidated_cached_answers: number }

export async function previewCorpus(data: { input_type: 'text' | 'pdf'; text?: string; file_base64?: string; first_page?: number; last_page?: number | null }): Promise<CorpusPreview> {
  const response = await client.apiCall.invoke({url:'/api/v1/curriculum/corpus/preview',method:'POST',data,options:{timeout:60000}});
  return response.data as CorpusPreview;
}

export async function importCorpus(data: { metadata: CorpusMetadata; passages: CorpusPassage[]; confirmed: boolean; source_id?: number | null; expected_revision?: string | null; file_sha256?: string | null }): Promise<CorpusImportResult> {
  const response = await client.apiCall.invoke({url:'/api/v1/curriculum/corpus/import',method:'POST',data});
  return response.data as CorpusImportResult;
}

export async function getCorpusSource(id: number): Promise<CorpusDetail> {
  const response = await client.apiCall.invoke({url:`/api/v1/curriculum/corpus/sources/${id}`,method:'GET',data:{}});
  return response.data as CorpusDetail;
}

export async function deleteCorpusSource(id: number, revision: string): Promise<void> {
  await client.apiCall.invoke({url:`/api/v1/curriculum/corpus/sources/${id}`,method:'DELETE',data:{expected_revision:revision}});
}

export function readPdf(file: File): Promise<string> {
  if (file.size>5*1024*1024) return Promise.reject(new Error('Choose a PDF no larger than 5 MB.'));
  return new Promise((resolve,reject)=>{
    const reader=new FileReader();
    reader.onload=()=>resolve(String(reader.result).split(',',2)[1]);
    reader.onerror=()=>reject(new Error('Could not read the PDF. Select it again.'));
    reader.readAsDataURL(file);
  });
}
