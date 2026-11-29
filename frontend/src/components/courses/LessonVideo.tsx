import { ExternalLink } from "lucide-react";

/** Embedded YouTube player for a lesson. Only the 11-character id from the API is used,
 *  so no arbitrary URL ever reaches the iframe. */
export default function LessonVideo({ videoId, title }: Readonly<{ videoId: string; title: string }>) {
  const params = new URLSearchParams({ rel: "0", modestbranding: "1", playsinline: "1", origin: window.location.origin });
  return (
    <figure className="mb-5">
      <div className="relative aspect-video overflow-hidden rounded-xl bg-slate-900 shadow-sm">
        <iframe
          key={videoId}
          className="absolute inset-0 h-full w-full"
          // youtube.com rather than youtube-nocookie.com: the privacy domain ignores the viewer's
          // YouTube sign-in, so its "confirm you're not a bot" check can block playback.
          src={`https://www.youtube.com/embed/${videoId}?${params}`}
          title={`Video: ${title}`}
          loading="lazy"
          // YouTube refuses to play embeds that send no referrer ("Error 153").
          referrerPolicy="strict-origin-when-cross-origin"
          allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share"
          allowFullScreen
        />
      </div>
      <figcaption className="mt-2 flex justify-end">
        <a
          href={`https://www.youtube.com/watch?v=${videoId}`}
          target="_blank"
          rel="noreferrer"
          className="inline-flex items-center gap-1 text-xs text-slate-500 hover:text-brand-600"
        >
          Watch on YouTube <ExternalLink className="h-3 w-3" aria-hidden />
        </a>
      </figcaption>
    </figure>
  );
}
