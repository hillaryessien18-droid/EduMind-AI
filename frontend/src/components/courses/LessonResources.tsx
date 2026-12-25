import { Download, FileArchive, FileAudio, FileCode, FileImage, FileSpreadsheet, FileText, Lock, Paperclip, Presentation, Trash2, Upload } from "lucide-react";
import { useRef, useState, type FormEvent } from "react";
import { api, errorMessage } from "../../lib/api";
import { formatBytes } from "../../lib/format";
import type { Lesson, LessonResource } from "../../lib/types";

/** Must match the backend's RESOURCE_TYPES (courses/validators.py). */
export const ACCEPTED_TYPES = [
  ".pdf", ".doc", ".docx", ".ppt", ".pptx", ".xls", ".xlsx", ".odt", ".ods", ".odp", ".epub", ".zip", ".rtf",
  ".txt", ".md", ".csv", ".json", ".py", ".ipynb", ".sql", ".png", ".jpg", ".jpeg", ".webp", ".gif", ".mp3", ".m4a",
].join(",");

function FileIcon({ ext }: Readonly<{ ext: string }>) {
  const cls = "h-5 w-5";
  if (["ppt", "pptx", "odp"].includes(ext)) return <Presentation className={`${cls} text-orange-500`} aria-hidden />;
  if (["xls", "xlsx", "ods", "csv"].includes(ext)) return <FileSpreadsheet className={`${cls} text-emerald-500`} aria-hidden />;
  if (["png", "jpg", "jpeg", "webp", "gif"].includes(ext)) return <FileImage className={`${cls} text-sky-500`} aria-hidden />;
  if (["mp3", "m4a"].includes(ext)) return <FileAudio className={`${cls} text-pink-500`} aria-hidden />;
  if (["zip"].includes(ext)) return <FileArchive className={`${cls} text-amber-500`} aria-hidden />;
  if (["py", "ipynb", "json", "sql"].includes(ext)) return <FileCode className={`${cls} text-violet-500`} aria-hidden />;
  return <FileText className={`${cls} text-brand-500`} aria-hidden />;
}

/** Start a download from a short-lived link without leaving the page. */
function startDownload(url: string, fileName: string) {
  const a = document.createElement("a");
  a.href = url;
  a.download = fileName;
  a.rel = "noopener";
  document.body.appendChild(a);
  a.click();
  a.remove();
}

/**
 * Files for this study session (slides, worksheets, notes, code). Students with access to the
 * lesson download them; the course author and admins upload and remove them.
 */
export default function LessonResources({ lesson, canManage, onChanged, onMessage }: Readonly<{
  lesson: Lesson;
  canManage: boolean;
  onChanged: () => void;
  onMessage: (message: string, error?: boolean) => void;
}>) {
  const [busy, setBusy] = useState<number | null>(null);
  const [uploading, setUploading] = useState(false);
  const [title, setTitle] = useState("");
  const [file, setFile] = useState<File | null>(null);
  // One key per chosen file: retrying after a timeout reuses it, so the server returns the
  // file it already stored instead of saving a duplicate.
  const [uploadKey, setUploadKey] = useState("");
  const input = useRef<HTMLInputElement>(null);
  const resources = lesson.resources ?? [];

  if (!canManage && resources.length === 0) return null;

  const download = async (r: LessonResource) => {
    setBusy(r.id);
    try {
      const { data } = await api.post<{ url: string; file_name: string }>(`/lesson-resources/${r.id}/download/`);
      startDownload(data.url, data.file_name);
    } catch (e) {
      onMessage(errorMessage(e, "We couldn't start the download."), true);
    } finally {
      setBusy(null);
    }
  };

  const remove = async (r: LessonResource) => {
    if (!window.confirm(`Remove "${r.title}" from this lesson? Students will no longer be able to download it.`)) return;
    setBusy(r.id);
    try {
      await api.delete(`/lesson-resources/${r.id}/`);
      onMessage("File removed.");
      onChanged();
    } catch (e) {
      onMessage(errorMessage(e), true);
    } finally {
      setBusy(null);
    }
  };

  const submit = async (e: FormEvent) => {
    e.preventDefault();
    if (!file) return;
    setUploading(true);
    const body = new FormData();
    body.append("lesson", String(lesson.id));
    body.append("file", file);
    if (title.trim()) body.append("title", title.trim());
    try {
      await api.post("/lesson-resources/", body, { timeout: 120000, headers: { "Idempotency-Key": uploadKey } });
      onMessage("File added. Enrolled students can download it now.");
      setTitle("");
      setFile(null);
      setUploadKey("");
      if (input.current) input.current.value = "";
      onChanged();
    } catch (err) {
      onMessage(errorMessage(err, "The file couldn't be uploaded."), true);
    } finally {
      setUploading(false);
    }
  };

  return (
    <section aria-labelledby={`resources-${lesson.id}`} className="mt-6 rounded-xl border border-slate-200 p-4 dark:border-white/10">
      <h3 id={`resources-${lesson.id}`} className="flex items-center gap-2 font-semibold text-slate-900 dark:text-white">
        <Paperclip className="h-4 w-4 text-brand-500" aria-hidden /> Session files
        {resources.length > 0 && <span className="text-xs font-normal text-slate-500">({resources.length})</span>}
      </h3>
      {lesson.locked && resources.length > 0 && (
        <p className="mt-1 text-xs text-slate-500">Enroll in the course to download these files.</p>
      )}
      {resources.length === 0 && <p className="mt-2 text-sm text-slate-500">No files yet. Add slides, worksheets or notes for this session.</p>}
      {resources.length > 0 && (
        <ul className="mt-3 divide-y divide-slate-100 dark:divide-white/5">
          {resources.map((r) => (
            <li key={r.id} className="flex items-center gap-3 py-2">
              <FileIcon ext={r.extension} />
              <div className="min-w-0 flex-1">
                <p className="truncate text-sm font-medium text-slate-800 dark:text-slate-100">{r.title}</p>
                <p className="truncate text-xs text-slate-500">{r.extension.toUpperCase()} · {formatBytes(r.file_size)} · {r.file_name}</p>
              </div>
              {lesson.locked ? (
                <Lock className="h-4 w-4 text-slate-400" aria-label="Locked: enroll to download" />
              ) : (
                <button type="button" className="btn-soft shrink-0" onClick={() => download(r)} disabled={busy === r.id} aria-label={`Download ${r.title}`}>
                  <Download className="h-4 w-4" aria-hidden /> <span className="hidden sm:inline">{busy === r.id ? "Preparing…" : "Download"}</span>
                </button>
              )}
              {canManage && (
                <button type="button" className="btn-ghost shrink-0 px-2" onClick={() => remove(r)} disabled={busy === r.id} aria-label={`Remove ${r.title}`}>
                  <Trash2 className="h-4 w-4" aria-hidden />
                </button>
              )}
            </li>
          ))}
        </ul>
      )}
      {canManage && (
        <form onSubmit={submit} className="mt-3 flex flex-col gap-2 border-t border-slate-100 pt-3 sm:flex-row sm:items-end dark:border-white/5">
          <label className="block flex-1 text-xs font-medium text-slate-600 dark:text-slate-300">File
            <input ref={input} type="file" accept={ACCEPTED_TYPES} required className="input mt-1 text-sm"
              onChange={(e) => { setFile(e.target.files?.[0] ?? null); setUploadKey(crypto.randomUUID()); }} />
          </label>
          <label className="block flex-1 text-xs font-medium text-slate-600 dark:text-slate-300">Title (optional)
            <input maxLength={160} className="input mt-1 text-sm" placeholder="e.g. Week 1 slides" value={title}
              onChange={(e) => { setTitle(e.target.value); setUploadKey(crypto.randomUUID()); }} />
          </label>
          <button className="btn-primary shrink-0" disabled={!file || uploading}>
            <Upload className="h-4 w-4" aria-hidden /> {uploading ? "Uploading…" : "Add file"}
          </button>
        </form>
      )}
      {canManage && <p className="mt-2 text-xs text-slate-400">PDF, Word, PowerPoint, Excel, text, code, images, audio or ZIP. Only students with access to this course can download.</p>}
    </section>
  );
}
