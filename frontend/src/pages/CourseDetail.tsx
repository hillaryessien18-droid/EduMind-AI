import { Award, BookOpen, CheckCircle2, Circle, ClipboardCheck, Clock, Lock, Users } from "lucide-react";
import { useCallback, useEffect, useRef, useState } from "react";
import { isAxiosError } from "axios";
import ReactMarkdown from "react-markdown";
import { Link, useParams, useSearchParams } from "react-router-dom";
import CourseCover from "../components/courses/CourseCover";
import CourseSchedule from "../components/courses/CourseSchedule";
import LessonResources from "../components/courses/LessonResources";
import CourseProgress from "../components/courses/CourseProgress";
import LessonVideos from "../components/courses/LessonVideos";
import TutorCard from "../components/courses/TutorCard";
import CheckoutModal from "../components/payments/CheckoutModal";
import { ErrorState, Spinner, Toast, type ToastMessage } from "../components/ui/States";
import { useAuth } from "../context/AuthContext";
import { api, errorMessage } from "../lib/api";
import { categoryStyle, formatPrice } from "../lib/format";
import type { Course, Lesson, Paginated, Quiz } from "../lib/types";

export default function CourseDetail() {
  const { id } = useParams();
  const [course, setCourse] = useState<Course | null>(null);
  const [error, setError] = useState("");
  const [active, setActive] = useState<Lesson | null>(null);
  const [toast, setToast] = useState<ToastMessage | null>(null);
  const [checkout, setCheckout] = useState(false);
  const [quizzes, setQuizzes] = useState<Quiz[]>([]);
  const [openedAt, setOpenedAt] = useState(Date.now());
  const { user } = useAuth();
  const [params, setParams] = useSearchParams();

  const latestLoad = useRef(0);
  const currentId = useRef(id);
  currentId.current = id;
  const load = useCallback(() => {
    // A late callback (e.g. after enrolling) from a course you've since left must not reload it here.
    if (id !== currentId.current) return;
    setError("");
    const request = ++latestLoad.current;
    api.get<Course>(`/courses/${id}/`).then((r) => {
      // Only the newest load for the course still on screen may update the page.
      if (request !== latestLoad.current || id !== currentId.current) return;
      setCourse(r.data);
      // Keep the open lesson, but take its fresh copy (e.g. after a file was added).
      const all = r.data.modules?.flatMap((m) => m.lessons) ?? [];
      setActive((prev) => (prev && all.find((l) => l.id === prev.id)) ?? all[0] ?? null);
    }).catch((e) => { if (request === latestLoad.current) setError(errorMessage(e, "Course not found.")); });
  }, [id]);
  useEffect(() => {
    load();
    // Leaving this course (or reloading): any response still on its way is out of date.
    return () => { latestLoad.current += 1; };
  }, [load]);
  useEffect(() => setOpenedAt(Date.now()), [active?.id]);
  useEffect(() => {
    let current = true; // ignore a late answer for a course you've navigated away from
    api.get<Paginated<Quiz>>("/quizzes/", { params: { course: id, page_size: 48 } })
      .then((r) => { if (current) setQuizzes(r.data.results); })
      .catch(() => { if (current) setQuizzes([]); });
    return () => { current = false; };
  }, [id]);

  const fail = (e: unknown) => setToast({ message: errorMessage(e), error: true });

  // Arriving from a catalog "Enroll" button on a paid course: open the payment choice right away.
  useEffect(() => {
    if (!course || params.get("checkout") !== "1") return;
    setParams({}, { replace: true });
    if (!course.is_enrolled && course.payment?.status !== "awaiting_review") setCheckout(true);
  }, [course, params, setParams]);

  const enroll = async () => {
    const owns = user?.role === "admin" || course?.instructor.id === user?.id;
    const paid = course?.payment?.status === "successful";
    if (Number(course?.price) > 0 && !owns && !paid) { setCheckout(true); return; }
    try {
      await api.post(`/courses/${id}/enroll/`);
      setToast({ message: "You're enrolled! A confirmation is on its way to your inbox." });
      load();
    } catch (e) {
      if (isAxiosError(e) && e.response?.status === 402) setCheckout(true); else fail(e);
    }
  };

  const complete = async (lesson: Lesson) => {
    try {
      const { data } = await api.post<{ certificate: string | null }>(
        `/lessons/${lesson.id}/complete/`, { time_spent_seconds: Math.round((Date.now() - openedAt) / 1000) },
      );
      setToast({ message: data.certificate && !course?.certificate ? "Course complete! Your certificate is ready." : "Lesson marked complete." });
      setActive({ ...lesson, completed: true });
      load();
    } catch (e) { fail(e); }
  };

  if (error) return <ErrorState message={error} onRetry={load} />;
  if (!course) return <div className="grid place-items-center py-24"><Spinner label="Loading course" /></div>;

  const lessons = course.modules?.flatMap((m) => m.lessons) ?? [];
  // In course order: each quiz after the lesson it follows, tests (e.g. the final test) last.
  const position = (q: Quiz) => (q.kind === "test" ? Infinity : lessons.findIndex((l) => l.id === q.lesson));
  const orderedQuizzes = [...quizzes].sort((a, b) => position(a) - position(b));
  const canManage = user?.role === "admin" || course.instructor.id === user?.id;
  const done = lessons.filter((l) => l.completed).length;
  const selfPacedMinutes = lessons.reduce((sum, l) => sum + l.estimated_minutes, 0);

  return (
    <div className="space-y-6">
      <div className="card overflow-hidden lg:flex">
        <CourseCover course={course} className="h-48 lg:h-auto lg:w-80" />
        <div className="flex-1 p-6">
          <span className={`rounded-md px-2 py-0.5 text-xs font-medium ${categoryStyle(course.category?.color).pill}`}>{course.category?.name ?? "General"}</span>
          <h1 className="mt-2 text-2xl font-semibold text-slate-900 dark:text-white">{course.title}</h1>
          <p className="mt-2 text-sm text-slate-500">{course.description || "No description yet."}</p>
          <div className="mt-4 flex flex-wrap items-center gap-4 text-sm text-slate-500">
            <span>By <b className="text-slate-800 dark:text-slate-200">{course.instructor.display_name}</b></span>
            <span className="flex items-center gap-1"><Users className="h-4 w-4" /> {course.student_count} learners</span>
            <span className="capitalize">{course.level}</span>
            <span className="text-lg font-semibold text-slate-900 dark:text-white">{formatPrice(course.price)}</span>
          </div>
          <CourseSchedule course={course} className="mt-3 text-sm text-slate-600 dark:text-slate-300" />
          <div className="mt-5 flex gap-2">
            {course.is_enrolled ? (
              <span className="btn-soft">Enrolled · {done}/{lessons.length} lessons done</span>
            ) : course.payment?.status === "awaiting_review" ? (
              <span className="btn-soft">Bank transfer under review · we'll email you once it's confirmed</span>
            ) : course.status === "published" ? (
              <button className="btn-primary" onClick={enroll}>
                {Number(course.price) > 0 && course.payment?.status !== "successful" ? `Enroll now · ${formatPrice(course.price)}` : "Enroll now"}
              </button>
            ) : (
              <span className="btn-ghost">Draft: publish it to allow enrollment</span>
            )}
            <Link to="/tutor" className="btn-ghost">Ask the AI tutor</Link>
          </div>
        </div>
      </div>

      {course.certificate && (
        <div className="flex flex-wrap items-center gap-4 rounded-2xl border border-amber-200 bg-amber-50 p-5 dark:border-amber-500/30 dark:bg-amber-500/10">
          <span className="grid h-11 w-11 place-items-center rounded-xl bg-amber-100 text-amber-600 dark:bg-amber-500/20"><Award className="h-6 w-6" aria-hidden /></span>
          <div className="flex-1">
            <p className="font-semibold text-slate-900 dark:text-white">You've completed this course</p>
            <p className="text-sm text-slate-600 dark:text-slate-300">Your certificate of completion is ready to view, print or share.</p>
          </div>
          <Link to={`/certificates/${course.certificate}`} className="btn-primary">View certificate</Link>
        </div>
      )}
      {course.progress && <CourseProgress progress={course.progress} certificate={course.certificate} />}

      <div className="grid gap-4 xl:grid-cols-3">
        <aside className="card p-4">
          <h2 className="font-semibold">Course outline</h2>
          {lessons.length > 0 && (
            <p className="mb-3 mt-1 flex flex-wrap items-center gap-x-3 text-xs text-slate-500">
              <span className="flex items-center gap-1"><BookOpen className="h-3.5 w-3.5" aria-hidden />{course.modules?.length} modules · {lessons.length} lessons</span>
              <span className="flex items-center gap-1"><Clock className="h-3.5 w-3.5" aria-hidden />{Math.round(selfPacedMinutes / 6) / 10} hrs of self-paced study</span>
            </p>
          )}
          {(course.modules ?? []).length === 0 && <p className="text-sm text-slate-500">No modules yet.</p>}
          {course.modules?.map((m) => (
            <div key={m.id} className="mb-4">
              <p className="mb-1 text-xs font-semibold uppercase tracking-wide text-slate-400">Module {m.order}: {m.title}</p>
              <ul>
                {m.lessons.map((l) => (
                  <li key={l.id}>
                    <button onClick={() => setActive(l)} className={`flex w-full items-center gap-2 rounded-lg px-2 py-1.5 text-left text-sm ${active?.id === l.id ? "bg-brand-50 text-brand-700 dark:bg-white/10 dark:text-white" : "hover:bg-slate-50 dark:hover:bg-white/5"}`}>
                      {l.completed ? <CheckCircle2 className="h-4 w-4 text-emerald-500" /> : <Circle className="h-4 w-4 text-slate-300" />}
                      <span className="flex-1 truncate">{l.title}</span>
                      <span className="text-xs text-slate-400">{l.estimated_minutes}m</span>
                    </button>
                  </li>
                ))}
              </ul>
            </div>
          ))}
        </aside>
        <section className="card min-w-0 p-6 xl:col-span-2">
          {active ? (
            <>
              <div className="mb-4 flex items-center justify-between gap-3">
                <h2 className="text-lg font-semibold">{active.title}</h2>
                <span className="flex items-center gap-1 text-xs text-slate-500"><Clock className="h-3.5 w-3.5" /> {active.estimated_minutes} min</span>
              </div>
              {active.locked ? (
                <div className="flex flex-col items-center rounded-xl border border-dashed border-slate-200 px-6 py-10 text-center dark:border-white/10">
                  <Lock className="h-8 w-8 text-slate-400" aria-hidden />
                  <p className="mt-3 font-medium text-slate-900 dark:text-white">Enroll to unlock this lesson</p>
                  <p className="mt-1 max-w-sm text-sm text-slate-500">The outline is free to browse. Lessons, quizzes and tests open once you're enrolled{Number(course.price) > 0 ? " and your payment is confirmed" : ""}.</p>
                  {course.status === "published" && course.payment?.status !== "awaiting_review" && (
                    <button className="btn-primary mt-4" onClick={enroll}>Enroll now</button>
                  )}
                </div>
              ) : (
                <>
                  <LessonVideos key={active.id} lesson={active} />
                  <div className="prose-chat text-sm leading-relaxed"><ReactMarkdown>{active.content || "_This lesson has no content yet._"}</ReactMarkdown></div>
                </>
              )}
              <LessonResources key={active.id} lesson={active} canManage={canManage} onChanged={load}
                onMessage={(message, error) => setToast({ message, error })} />
              {course.is_enrolled && (
                <button className="btn-primary mt-6" disabled={active.completed} onClick={() => complete(active)}>
                  {active.completed ? "Completed" : "Mark as complete"}
                </button>
              )}
            </>
          ) : (
            <p className="text-sm text-slate-500">Select a lesson to start.</p>
          )}
        </section>
      </div>
      {quizzes.length > 0 && (
        <section className="card p-5">
          <h2 className="mb-3 flex items-center gap-2 font-semibold"><ClipboardCheck className="h-5 w-5 text-brand-500" aria-hidden /> Quizzes &amp; tests</h2>
          <ul className="grid gap-2 sm:grid-cols-2">
            {orderedQuizzes.map((q) => (
              <li key={q.id}>
                <Link to={`/quizzes/${q.id}`} className="flex items-center gap-3 rounded-xl border border-slate-200 p-3 hover:border-brand-300 dark:border-white/10">
                  <span className={`rounded-md px-2 py-0.5 text-xs font-medium ${q.kind === "test" ? "bg-accent-500/10 text-accent-600" : "bg-brand-50 text-brand-700 dark:bg-brand-500/10 dark:text-brand-200"}`}>{q.kind === "test" ? "Test" : "Quiz"}</span>
                  <span className="min-w-0 flex-1 truncate text-sm font-medium">{q.title}</span>
                  {q.locked ? <Lock className="h-4 w-4 text-slate-400" aria-label="Locked" /> : <span className="text-xs text-slate-500">{q.question_count} questions</span>}
                </Link>
              </li>
            ))}
          </ul>
        </section>
      )}
      <TutorCard tutor={course.instructor} />
      {checkout && (
        <CheckoutModal course={course} onClose={() => setCheckout(false)}
          onSubmitted={(message) => { setCheckout(false); setToast({ message }); load(); }} />
      )}
      {toast && <Toast {...toast} onClose={() => setToast(null)} />}
    </div>
  );
}
