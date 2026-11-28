import { BookOpen, Users } from "lucide-react";
import { initials } from "../../lib/format";
import type { Instructor } from "../../lib/types";

/** "About the tutor" card on a course page: profile and teaching record. */
export default function TutorCard({ tutor }: { tutor: Instructor }) {
  return (
    <section className="card p-6" aria-labelledby="tutor-heading">
      <h2 id="tutor-heading" className="font-semibold">About the tutor</h2>
      <div className="mt-4 flex flex-col gap-5 sm:flex-row">
        <span className="grid h-16 w-16 shrink-0 place-items-center rounded-2xl bg-brand-50 text-xl font-semibold text-brand-600 dark:bg-brand-500/20 dark:text-brand-200">
          {initials(tutor.display_name)}
        </span>
        <div className="flex-1">
          <p className="text-lg font-semibold text-slate-900 dark:text-white">{tutor.display_name}</p>
          {tutor.expertise && <p className="text-sm font-medium text-brand-600 dark:text-brand-300">{tutor.expertise}</p>}
          <p className="mt-2 text-sm leading-relaxed text-slate-600 dark:text-slate-300">
            {tutor.bio || "This tutor hasn't added a bio yet."}
          </p>
          <div className="mt-4 flex flex-wrap gap-3 text-sm">
            {tutor.student_count !== undefined && (
              <span className="flex items-center gap-2 rounded-lg bg-slate-50 px-3 py-2 dark:bg-white/5">
                <Users className="h-4 w-4 text-brand-500" aria-hidden />
                <b>{tutor.student_count}</b> {tutor.student_count === 1 ? "student" : "students"} taught so far
              </span>
            )}
            {tutor.course_count !== undefined && (
              <span className="flex items-center gap-2 rounded-lg bg-slate-50 px-3 py-2 dark:bg-white/5">
                <BookOpen className="h-4 w-4 text-brand-500" aria-hidden />
                <b>{tutor.course_count}</b> published {tutor.course_count === 1 ? "course" : "courses"}
              </span>
            )}
          </div>
        </div>
      </div>
    </section>
  );
}
