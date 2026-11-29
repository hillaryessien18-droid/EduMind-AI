/** Embedded YouTube player for a lesson, played right on the page. Only the 11-character id
 *  from the API is used, so no arbitrary URL ever reaches the iframe. */
export default function LessonVideo({ videoId, title }: Readonly<{ videoId: string; title: string }>) {
  const params = new URLSearchParams({
    rel: "0", // related videos at the end come from the same channel only
    iv_load_policy: "3", // no annotation pop-ups linking off the page
    playsinline: "1", // play inside the page on iPhone instead of going full screen
    origin: window.location.origin,
  });
  return (
    <div className="relative mb-5 aspect-video overflow-hidden rounded-xl bg-slate-900 shadow-sm">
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
  );
}
