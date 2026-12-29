import { Award, BookOpen, CheckCircle2, ClipboardCheck, ListChecks } from "lucide-react";
import { Link } from "react-router-dom";
import type { CourseProgress as Progress } from "../../lib/types";

type Step = { icon: typeof BookOpen; label: string; detail: string; done: number; total: number; required: boolean };

/** Every step from first lesson to certificate, so a student always knows what's left. */
export default function CourseProgress({ progress, certificate }: Readonly<{ progress: Progress; certificate?: string | null }>) {
  const steps: Step[] = [
    { icon: BookOpen, label: "Lessons", detail: "Mark each lesson complete", done: progress.lessons_done, total: progress.lessons_total, required: true },
    { icon: ListChecks, label: "Topic quizzes", detail: `Practice: score ${progress.pass_percent}% or more`, done: progress.quizzes_passed, total: progress.quizzes_total, required: false },
    { icon: ClipboardCheck, label: "Final test", detail: `Pass with ${progress.pass_percent}% or more`, done: progress.tests_passed, total: progress.tests_total, required: true },
  ].filter((s) => s.total > 0);
  const next = steps.find((s) => s.required && s.done < s.total);
  const required = steps.filter((s) => s.required);
  const percent = Math.round((100 * required.reduce((n, s) => n + s.done, 0)) / Math.max(1, required.reduce((n, s) => n + s.total, 0)));

  return (
    <section className="card p-5" aria-label="Your progress">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <h2 className="font-semibold text-slate-900 dark:text-white">Your progress</h2>
        <span className="text-sm text-slate-500">{progress.complete ? "Course complete" : `${percent}% of the way to your certificate`}</span>
      </div>
      <ol className="mt-4 grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
        {steps.map((s) => {
          const finished = s.done >= s.total;
          return (
            <li key={s.label} className={`rounded-xl border p-3 ${s === next ? "border-brand-300 bg-brand-50/60 dark:border-brand-400/50 dark:bg-white/5" : "border-slate-200 dark:border-white/10"}`}>
              <div className="flex items-center gap-2 text-sm font-medium text-slate-800 dark:text-slate-100">
                {finished ? <CheckCircle2 className="h-4 w-4 text-emerald-500" aria-hidden /> : <s.icon className="h-4 w-4 text-brand-500" aria-hidden />}
                {s.label}
                <span className="ml-auto text-xs text-slate-500">{s.done}/{s.total}</span>
              </div>
              <div className="mt-2 h-1.5 overflow-hidden rounded-full bg-slate-100 dark:bg-white/10" role="progressbar"
                aria-label={`${s.label}: ${s.done} of ${s.total}`} aria-valuemin={0} aria-valuemax={s.total} aria-valuenow={s.done}>
                <div className={`h-full rounded-full ${finished ? "bg-emerald-500" : "bg-brand-500"}`} style={{ width: `${(100 * Math.min(s.done, s.total)) / s.total}%` }} />
              </div>
              <p className="mt-2 text-xs text-slate-500">{s === next ? `Next: ${s.detail.toLowerCase()}` : s.detail}</p>
            </li>
          );
        })}
        <li className={`rounded-xl border p-3 ${progress.complete ? "border-amber-300 bg-amber-50 dark:border-amber-500/40 dark:bg-amber-500/10" : "border-dashed border-slate-200 dark:border-white/10"}`}>
          <div className="flex items-center gap-2 text-sm font-medium text-slate-800 dark:text-slate-100">
            <Award className={`h-4 w-4 ${progress.complete ? "text-amber-500" : "text-slate-400"}`} aria-hidden /> Certificate
          </div>
          {certificate ? (
            <Link to={`/certificates/${certificate}`} className="mt-2 inline-block text-xs font-medium text-brand-600 hover:underline">View your certificate</Link>
          ) : (
            <p className="mt-2 text-xs text-slate-500">Issued automatically when the steps above are done.</p>
          )}
        </li>
      </ol>
    </section>
  );
}
