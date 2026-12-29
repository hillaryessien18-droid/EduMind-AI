import { Award, CheckCircle2, Clock, Lock, XCircle } from "lucide-react";
import { useCallback, useEffect, useRef, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { ErrorState, Spinner } from "../components/ui/States";
import { api, errorMessage } from "../lib/api";
import type { Quiz, QuizAttempt } from "../lib/types";

/** Matches the backend's PASS_PERCENT (courses/models.py). */
const PASS_PERCENT = 60;

/** Take a quiz or test. Grading happens on the server; correct answers are revealed only in the result. */
export default function QuizPage() {
  const { id } = useParams();
  const [quiz, setQuiz] = useState<Quiz | null>(null);
  const [responses, setResponses] = useState<Record<string, string | number>>({});
  const [attempt, setAttempt] = useState<QuizAttempt | null>(null);
  const [error, setError] = useState("");
  const [submitError, setSubmitError] = useState("");
  const [busy, setBusy] = useState(false);
  const [secondsLeft, setSecondsLeft] = useState<number | null>(null);
  const submitted = useRef(false);

  const load = useCallback(() => {
    setError("");
    api.get<Quiz>(`/quizzes/${id}/`).then((r) => {
      setQuiz(r.data);
      setSecondsLeft(r.data.time_limit_minutes && !r.data.locked ? r.data.time_limit_minutes * 60 : null);
    }).catch((e) => setError(errorMessage(e, "Quiz not found.")));
  }, [id]);
  useEffect(load, [load]);

  const submit = useCallback(async () => {
    if (submitted.current) return;
    submitted.current = true;
    setBusy(true);
    setSubmitError("");
    try {
      const { data } = await api.post<QuizAttempt>(`/quizzes/${id}/submit/`, { responses });
      setAttempt(data);
      setSecondsLeft(null);
      window.scrollTo({ top: 0, behavior: "smooth" });
    } catch (e) {
      submitted.current = false;
      setSubmitError(errorMessage(e));
    } finally {
      setBusy(false);
    }
  }, [id, responses]);

  // Count down a timed test and hand it in automatically when time runs out.
  useEffect(() => {
    if (secondsLeft === null || attempt) return;
    if (secondsLeft <= 0) { submit(); return; }
    const t = setTimeout(() => setSecondsLeft((s) => (s === null ? s : s - 1)), 1000);
    return () => clearTimeout(t);
  }, [secondsLeft, attempt, submit]);

  if (error) return <ErrorState message={error} onRetry={load} />;
  if (!quiz) return <div className="grid place-items-center py-24"><Spinner label="Loading" /></div>;

  const label = quiz.kind === "test" ? "Test" : "Quiz";
  const retake = () => { setAttempt(null); setResponses({}); submitted.current = false; load(); };

  if (quiz.locked) {
    return (
      <div className="card mx-auto max-w-lg p-8 text-center">
        <Lock className="mx-auto h-10 w-10 text-slate-400" aria-hidden />
        <h1 className="mt-4 text-lg font-semibold text-slate-900 dark:text-white">{quiz.title}</h1>
        <p className="mt-2 text-sm text-slate-500">This {label.toLowerCase()} opens once you're enrolled in the course.</p>
        <Link to={`/courses/${quiz.course}`} className="btn-primary mt-6">Go to the course</Link>
      </div>
    );
  }

  return (
    <div className="mx-auto max-w-3xl space-y-6">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div>
          <span className={`rounded-md px-2 py-0.5 text-xs font-medium ${quiz.kind === "test" ? "bg-accent-500/10 text-accent-600" : "bg-brand-50 text-brand-700 dark:bg-brand-500/10 dark:text-brand-200"}`}>{label}</span>
          <h1 className="mt-2 text-2xl font-semibold text-slate-900 dark:text-white">{quiz.title}</h1>
          <p className="mt-1 text-sm text-slate-500">{quiz.question_count} questions{quiz.time_limit_minutes ? ` · ${quiz.time_limit_minutes} min time limit` : ""}</p>
        </div>
        {secondsLeft !== null && !attempt && (
          <span className={`flex items-center gap-1 rounded-lg px-3 py-1.5 font-mono text-sm ${secondsLeft < 60 ? "bg-red-50 text-red-700" : "bg-slate-100 text-slate-700 dark:bg-white/10 dark:text-slate-200"}`}>
            <Clock className="h-4 w-4" aria-hidden />{Math.floor(secondsLeft / 60)}:{String(secondsLeft % 60).padStart(2, "0")}
          </span>
        )}
      </div>

      {attempt && (
        <div className={`card p-5 ${attempt.percent >= PASS_PERCENT ? "border-emerald-200" : "border-red-200"}`}>
          <p className="text-sm text-slate-500">Your score</p>
          <p className="text-3xl font-semibold text-slate-900 dark:text-white">{attempt.percent}% <span className="text-base font-normal text-slate-500">({attempt.score}/{attempt.max_score} points)</span></p>
          <p className={`mt-1 text-sm font-medium ${attempt.percent >= PASS_PERCENT ? "text-emerald-600" : "text-red-600"}`}>
            {attempt.percent >= PASS_PERCENT ? "Passed" : `Not passed yet: you need ${PASS_PERCENT}% or more. Review the explanations and try again.`}
          </p>
          {attempt.certificate && (
            <Link to={`/certificates/${attempt.certificate}`} className="mt-3 flex items-center gap-2 rounded-xl bg-amber-50 p-3 text-sm font-medium text-amber-800 dark:bg-amber-500/10 dark:text-amber-200">
              <Award className="h-5 w-5" aria-hidden /> Course complete! Your certificate is ready. View it now
            </Link>
          )}
          <div className="mt-4 flex gap-2">
            <button className="btn-soft" onClick={retake}>Try again</button>
            <Link to={`/courses/${quiz.course}`} className="btn-ghost">Back to the course</Link>
          </div>
        </div>
      )}

      {quiz.questions.length === 0 && <p className="text-sm text-slate-500">This {label.toLowerCase()} has no questions yet.</p>}
      <ol className="space-y-4">
        {quiz.questions.map((q, i) => {
          const result = attempt?.results[String(q.id)];
          return (
            <li key={q.id} className="card p-5">
              <div className="flex items-start gap-2">
                <p className="flex-1 font-medium text-slate-900 dark:text-white">{i + 1}. {q.prompt}</p>
                <span className="text-xs text-slate-400">{q.points} pt{q.points === 1 ? "" : "s"}</span>
                {result && (result.correct
                  ? <CheckCircle2 className="h-5 w-5 text-emerald-500" aria-label="Correct" />
                  : <XCircle className="h-5 w-5 text-red-500" aria-label="Incorrect" />)}
              </div>
              {q.type === "short" ? (
                <input className="input mt-3" disabled={!!attempt} placeholder="Your answer"
                  value={String(responses[q.id] ?? "")} onChange={(e) => setResponses({ ...responses, [q.id]: e.target.value })} />
              ) : (
                <div className="mt-3 space-y-2">
                  {q.answers.map((a) => {
                    const isCorrect = result?.correct_answers.includes(a.id);
                    const chosen = responses[q.id] === a.id;
                    return (
                      <label key={a.id} className={`flex cursor-pointer items-center gap-3 rounded-lg border px-3 py-2 text-sm ${
                        result && isCorrect ? "border-emerald-300 bg-emerald-50 dark:bg-emerald-500/10"
                          : result && chosen ? "border-red-300 bg-red-50 dark:bg-red-500/10"
                          : chosen ? "border-brand-500 bg-brand-50 dark:bg-brand-500/10" : "border-slate-200 dark:border-white/10"}`}>
                        <input type="radio" name={`q${q.id}`} disabled={!!attempt} checked={chosen}
                          onChange={() => setResponses({ ...responses, [q.id]: a.id })} />
                        {a.text}
                      </label>
                    );
                  })}
                </div>
              )}
              {result && !result.correct && q.type === "short" && (
                <p className="mt-2 text-sm text-slate-500">Accepted answer: <b>{result.correct_answers.join(" / ")}</b></p>
              )}
              {result?.explanation && <p className="mt-2 text-sm text-slate-500">{result.explanation}</p>}
            </li>
          );
        })}
      </ol>

      {!attempt && quiz.questions.length > 0 && (
        <div className="space-y-3">
          {submitError && <ErrorState message={submitError} />}
          <button className="btn-primary" disabled={busy} onClick={submit}>{busy ? "Submitting…" : `Submit ${label.toLowerCase()}`}</button>
        </div>
      )}
    </div>
  );
}
