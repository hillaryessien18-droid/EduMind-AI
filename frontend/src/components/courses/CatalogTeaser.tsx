import { ArrowRight, BookOpen, Users } from "lucide-react";
import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../../lib/api";
import { categoryStyle, formatPrice } from "../../lib/format";
import type { PublicCatalog, PublicCourse } from "../../lib/types";
import CourseCover from "./CourseCover";
import CourseSchedule from "./CourseSchedule";

function TeaserCard({ course }: { course: PublicCourse }) {
  const style = categoryStyle(course.category?.color);
  return (
    <Link
      to="/register"
      className="group flex flex-col overflow-hidden rounded-2xl border border-slate-200 bg-white text-left transition hover:-translate-y-0.5 hover:shadow-card dark:border-white/10 dark:bg-navy-800"
    >
      <CourseCover course={course} />
      <div className="flex flex-1 flex-col p-4 pt-5">
        <span className={`self-start rounded-md px-2 py-0.5 text-[11px] font-medium ${style.pill}`}>
          {course.category?.name ?? "General"}
        </span>
        <h3 className="mt-2 line-clamp-2 min-h-[2.75rem] text-[17px] font-semibold leading-snug text-slate-900 dark:text-white">
          {course.title}
        </h3>
        <p className="mt-1 truncate text-xs text-slate-500">
          By <span className="font-semibold text-slate-800 dark:text-slate-200">{course.instructor.display_name}</span>
        </p>
        <CourseSchedule course={course} className="mt-2 text-xs text-slate-500" />
        <div className="mt-auto flex items-end justify-between gap-2 pt-5">
          <div className="flex gap-3 text-xs text-slate-500">
            <span className="flex items-center gap-1"><BookOpen className="h-3.5 w-3.5" aria-hidden />{course.lesson_count} lessons</span>
            <span className="flex items-center gap-1"><Users className="h-3.5 w-3.5" aria-hidden />{course.student_count}</span>
          </div>
          <div className="flex shrink-0 items-end gap-2">
            {course.discount_percent > 0 && (
              <p className="text-[11px] leading-tight text-red-400 line-through">{formatPrice(course.original_price)}</p>
            )}
            <p className="text-xl font-semibold leading-none text-slate-900 dark:text-white">{formatPrice(course.price)}</p>
          </div>
        </div>
      </div>
    </Link>
  );
}

/** Landing-page preview of published courses. Renders nothing until there is something to show. */
export default function CatalogTeaser() {
  const [catalog, setCatalog] = useState<PublicCatalog | null>(null);

  useEffect(() => {
    // A failed teaser shouldn't put an error on the landing page; just leave the section out.
    api.get<PublicCatalog>("/catalog/").then((r) => setCatalog(r.data)).catch(() => {});
  }, []);

  if (!catalog || catalog.results.length === 0) return null;

  const remaining = catalog.total_courses - catalog.results.length;
  return (
    <section aria-labelledby="catalog-heading" className="mx-auto max-w-6xl px-6 pb-20">
      <div className="mb-6 flex flex-wrap items-end justify-between gap-3">
        <div>
          <h2 id="catalog-heading" className="text-2xl font-semibold text-navy-900 dark:text-white">Popular courses</h2>
          <p className="mt-1 text-sm text-slate-500">
            {catalog.total_courses} {catalog.total_courses === 1 ? "course" : "courses"}
            {catalog.total_categories > 0 && ` across ${catalog.total_categories} ${catalog.total_categories === 1 ? "category" : "categories"}`}
          </p>
        </div>
        <Link to="/register" className="btn-ghost">
          {remaining > 0 ? `Sign up to see all ${catalog.total_courses}` : "Sign up to start learning"}
          <ArrowRight className="ml-1 h-4 w-4" aria-hidden />
        </Link>
      </div>
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {catalog.results.map((c) => <TeaserCard key={c.id} course={c} />)}
      </div>
    </section>
  );
}
