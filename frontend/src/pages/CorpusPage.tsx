import { useCallback, useEffect, useState } from 'react';
import { ExternalLink, Plus, Save, Trash2 } from 'lucide-react';
import { toast } from 'sonner';

import { client } from '@/lib/api';
import { CorpusSource, Coverage, errorText, fetchCoverage } from '@/lib/curriculum';

const EMPTY_FORM = {
  title: '',
  faculty: '',
  programme: '',
  programme_type: 'major',
  curriculum_year: '',
  source_url: '',
  source_type: 'handbook page',
  notes: '',
};

type SourceForm = typeof EMPTY_FORM;

/** Curator workspace: the Week 5 deliverable — build and tag the fixed corpus. */
const CorpusPage = () => {
  const [coverage, setCoverage] = useState<Coverage | null>(null);
  const [loading, setLoading] = useState(true);
  const [form, setForm] = useState<SourceForm>(EMPTY_FORM);
  const [saving, setSaving] = useState(false);
  const [editingId, setEditingId] = useState<number | null>(null);

  const load = useCallback(async () => {
    setLoading(true);
    try {
      setCoverage(await fetchCoverage());
    } catch (caught) {
      toast.error(errorText(caught));
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void load();
  }, [load]);

  const years = coverage?.years || [];
  const sources = coverage?.sources || [];

  const resetForm = () => {
    setForm({ ...EMPTY_FORM, curriculum_year: years[0] || '' });
    setEditingId(null);
  };

  const handleSave = async () => {
    if (!form.title.trim() || !form.programme.trim() || !form.curriculum_year.trim()) {
      toast.error('Title, programme and curriculum year are required.');
      return;
    }
    setSaving(true);
    try {
      const payload = {
        title: form.title.trim(),
        faculty: form.faculty.trim(),
        programme: form.programme.trim(),
        programme_type: form.programme_type,
        curriculum_year: form.curriculum_year.trim(),
        source_url: form.source_url.trim(),
        source_type: form.source_type,
        is_demo: editingId ? sources.find((source) => source.id === editingId)?.is_demo ?? true : false,
        notes: form.notes.trim(),
      };
      if (editingId) {
        await client.entities.curriculum_sources.update({ id: String(editingId), data: payload });
        toast.success('Corpus entry updated.');
      } else {
        await client.entities.curriculum_sources.create({ data: payload });
        toast.success('Corpus entry added. Add its passages in the database to make it retrievable.');
      }
      resetForm();
      await load();
    } catch (caught) {
      toast.error(errorText(caught));
    } finally {
      setSaving(false);
    }
  };

  const handleEdit = (source: CorpusSource) => {
    setEditingId(source.id);
    setForm({
      title: source.title,
      faculty: source.faculty,
      programme: source.programme,
      programme_type: source.programme_type,
      curriculum_year: source.curriculum_year,
      source_url: source.source_url,
      source_type: source.source_type || 'handbook page',
      notes: source.notes || '',
    });
  };

  const handleDelete = async (id: number) => {
    try {
      await client.entities.curriculum_sources.delete({ id: String(id) });
      toast.success('Corpus entry removed.');
      if (editingId === id) resetForm();
      await load();
    } catch (caught) {
      toast.error(errorText(caught));
    }
  };

  const field = (
    label: string,
    key: keyof SourceForm,
    placeholder: string,
    type: 'input' | 'select' = 'input',
    options: string[] = [],
  ) => (
    <label className="block">
      <span className="mb-1 block text-[13px] text-[#4A5468]">{label}</span>
      {type === 'select' ? (
        <select
          value={form[key]}
          onChange={(event) => setForm({ ...form, [key]: event.target.value })}
          className="min-h-[36px] w-full rounded border border-[#C4BDAD] bg-white px-2 text-[14px] text-[#16243D]"
        >
          {options.map((option) => (
            <option key={option} value={option}>
              {option}
            </option>
          ))}
        </select>
      ) : (
        <input
          value={form[key]}
          onChange={(event) => setForm({ ...form, [key]: event.target.value })}
          placeholder={placeholder}
          className="min-h-[36px] w-full rounded border border-[#C4BDAD] bg-white px-2 text-[14px] text-[#16243D] placeholder:text-[#7C8598]"
        />
      )}
    </label>
  );

  return (
    <main className="mx-auto max-w-[1200px] px-6 py-8 md:px-10">
      <div className="mb-6">
        <h1 className="font-display text-[28px] font-semibold leading-tight">Corpus curator</h1>
        <p className="mt-1 max-w-[72ch] text-[15px] text-[#4A5468]">
          Register each official handbook source with its faculty, programme and curriculum year. Retrieval
          filters by year before scoring, so a source tagged with the wrong year would leak into the wrong
          answer.
        </p>
      </div>

      <div className="grid grid-cols-1 gap-8 lg:grid-cols-[42fr_58fr]">
        <section className="paper-card h-fit px-4 py-4">
          <span className="label-caps">{editingId ? `Edit source #${editingId}` : 'Add a corpus source'}</span>
          <div className="mt-3 space-y-3">
            {field('Official title', 'title', 'BSc Economics — Major Requirements')}
            <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
              {field('Programme', 'programme', 'Economics')}
              {field('Faculty / department', 'faculty', 'Faculty of Business and Economics')}
            </div>
            <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
              {field('Programme type', 'programme_type', '', 'select', ['major', 'minor', 'course', 'policy'])}
              {field('Curriculum year', 'curriculum_year', '2025-26')}
            </div>
            <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
              {field('Source type', 'source_type', '', 'select', ['handbook page', 'pdf', 'syllabus'])}
              {field('Source URL', 'source_url', 'https://…')}
            </div>
            {field('Curator note', 'notes', 'Coverage caveats, missing sections, etc.')}
          </div>

          <div className="mt-4 flex flex-wrap gap-2">
            <button
              type="button"
              onClick={handleSave}
              disabled={saving}
              className="inline-flex min-h-[38px] items-center gap-2 rounded bg-[#1B3A6B] px-4 text-[14px] font-medium text-white transition-colors duration-150 hover:bg-[#142B50] disabled:bg-[#C4BDAD]"
            >
              {editingId ? <Save className="h-4 w-4" /> : <Plus className="h-4 w-4" />}
              {editingId ? 'Save changes' : 'Add source'}
            </button>
            {editingId && (
              <button
                type="button"
                onClick={resetForm}
                className="min-h-[38px] rounded border border-[#C4BDAD] px-4 text-[14px] text-[#4A5468] hover:bg-[#F4F1EA]"
              >
                Cancel
              </button>
            )}
          </div>
          <p className="mt-3 text-[12px] text-[#7C8598]">
            Passages (the retrievable text) are stored with the source so answers can quote them verbatim.
            Adding a source here registers the document; its passages are what retrieval actually ranks.
          </p>
        </section>

        <section>
          <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
            <span className="label-caps">
              {sources.length} source{sources.length === 1 ? '' : 's'} · {coverage?.chunk_count || 0} passages
              · {coverage?.cached_count || 0} cached answers
            </span>
            {loading && <span className="text-[13px] text-[#7C8598]">Refreshing…</span>}
          </div>

          {!loading && sources.length === 0 && (
            <div className="paper-card px-4 py-6 text-[14px] text-[#4A5468]">
              No sources loaded for this year. Use the form to register the first handbook document.
            </div>
          )}

          <div className="space-y-3">
            {sources.map((source) => (
              <article key={source.id} className="paper-card px-4 py-3">
                <div className="flex flex-wrap items-start justify-between gap-3">
                  <div>
                    <h2 className="text-[16px] font-semibold leading-snug">{source.title}</h2>
                    <p className="mt-1 text-[13px] text-[#4A5468]">
                      {source.programme} · {source.programme_type} · {source.faculty}
                    </p>
                    <div className="mt-2 flex flex-wrap items-center gap-2">
                      <span className="font-mono-code rounded-full border border-[#C4BDAD] px-2 py-0.5 text-[12px] text-[#4A5468]">
                        {source.curriculum_year}
                      </span>
                      <span className="rounded-full bg-[#F4F1EA] px-2 py-0.5 text-[12px] text-[#4A5468]">
                        {source.source_type}
                      </span>
                      {source.is_demo && (
                        <span className="rounded-full bg-[#FBF0DC] px-2 py-0.5 text-[12px] font-medium text-[#B4741A]">
                          DEMO seed
                        </span>
                      )}
                      {source.source_url && (
                        <a
                          href={source.source_url}
                          target="_blank"
                          rel="noreferrer"
                          className="inline-flex items-center gap-1 text-[12px] text-[#1B3A6B] underline underline-offset-2"
                        >
                          open source
                          <ExternalLink className="h-3 w-3" aria-hidden="true" />
                        </a>
                      )}
                    </div>
                    {source.notes && <p className="mt-2 text-[13px] text-[#7C8598]">{source.notes}</p>}
                  </div>
                  <div className="flex gap-2">
                    <button
                      type="button"
                      onClick={() => handleEdit(source)}
                      className="min-h-[34px] rounded border border-[#C4BDAD] px-3 text-[13px] text-[#16243D] hover:bg-[#F4F1EA]"
                    >
                      Edit
                    </button>
                    <button
                      type="button"
                      aria-label={`Delete ${source.title}`}
                      onClick={() => void handleDelete(source.id)}
                      className="inline-flex min-h-[34px] items-center gap-1 rounded border border-[#A3312A] px-3 text-[13px] text-[#A3312A] hover:bg-[#FBF0DC]"
                    >
                      <Trash2 className="h-3.5 w-3.5" aria-hidden="true" />
                      Delete
                    </button>
                  </div>
                </div>
              </article>
            ))}
          </div>
        </section>
      </div>
    </main>
  );
};

export default CorpusPage;
