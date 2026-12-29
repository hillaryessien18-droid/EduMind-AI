import { PlayCircle } from "lucide-react";
import { useState } from "react";
import type { Lesson } from "../../lib/types";
import LessonVideo from "./LessonVideo";

/** The lesson's main video plus its further videos; picking one plays it in the same player. */
export default function LessonVideos({ lesson }: Readonly<{ lesson: Lesson }>) {
  const videos = [
    ...(lesson.video_id ? [{ id: lesson.video_id, title: lesson.title, channel: "" }] : []),
    ...lesson.more_videos,
  ];
  const [current, setCurrent] = useState(videos[0]?.id);
  if (!videos.length) return null;
  const playing = videos.find((v) => v.id === current) ?? videos[0];

  return (
    <div className="mb-5">
      <LessonVideo videoId={playing.id} title={playing.title} />
      {videos.length > 1 && (
        <div className="-mt-2">
          <p className="mb-2 text-xs font-semibold uppercase tracking-wide text-slate-500">Videos for this session ({videos.length})</p>
          <ul className="grid gap-2 sm:grid-cols-3">
            {videos.map((v, i) => (
              <li key={v.id}>
                <button
                  onClick={() => setCurrent(v.id)}
                  aria-pressed={v.id === playing.id}
                  className={`flex w-full gap-2 rounded-lg border p-1.5 text-left transition ${v.id === playing.id ? "border-brand-400 bg-brand-50 dark:border-brand-400/60 dark:bg-white/10" : "border-slate-200 hover:bg-slate-50 dark:border-white/10 dark:hover:bg-white/5"}`}
                >
                  <span className="relative aspect-video w-24 shrink-0 overflow-hidden rounded-md bg-slate-200 dark:bg-white/10">
                    <img src={`https://i.ytimg.com/vi/${v.id}/mqdefault.jpg`} alt="" loading="lazy" className="h-full w-full object-cover" />
                    {v.id === playing.id && <PlayCircle className="absolute inset-0 m-auto h-6 w-6 text-white drop-shadow" aria-hidden />}
                  </span>
                  <span className="min-w-0 text-xs">
                    <span className="line-clamp-2 font-medium text-slate-800 dark:text-slate-100">{i === 0 && lesson.video_id ? "Main lesson video" : v.title}</span>
                    {v.channel && <span className="mt-0.5 block truncate text-slate-500">{v.channel}</span>}
                  </span>
                </button>
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}
