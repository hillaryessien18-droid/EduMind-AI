import { CalendarDays, Video } from "lucide-react";
import { formatDuration } from "../../lib/format";
import type { Course } from "../../lib/types";

/** Live online class hours and time to complete; fields a tutor left blank are skipped. */
export default function CourseSchedule({ course, className = "" }: {
  course: Pick<Course, "class_hours" | "duration_weeks">; className?: string;
}) {
  const { class_hours: hours, duration_weeks: weeks } = course;
  if (!hours && !weeks) return null;
  return (
    <div className={`flex flex-wrap gap-x-3 gap-y-1 ${className}`}>
      {!!hours && (
        <span className="flex items-center gap-1"><Video className="h-3.5 w-3.5" aria-hidden />{hours} hrs of live classes</span>
      )}
      {!!weeks && (
        <span className="flex items-center gap-1"><CalendarDays className="h-3.5 w-3.5" aria-hidden />{formatDuration(weeks)}</span>
      )}
    </div>
  );
}
