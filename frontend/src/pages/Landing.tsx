import { BarChart3, Bot, BookOpen, CheckCircle2 } from "lucide-react";
import { Link } from "react-router-dom";
import CatalogTeaser from "../components/courses/CatalogTeaser";
import LessonVideo from "../components/courses/LessonVideo";
import PublicShell from "../components/layout/PublicShell";

const features = [
  { icon: Bot, title: "AI personal tutor", text: "Step-by-step explanations, hints before answers, and a Socratic mode." },
  { icon: BookOpen, title: "Structured courses", text: "Modules and lessons built by tutors, with enrollment and progress." },
  { icon: CheckCircle2, title: "Fair quizzes", text: "Objective questions are graded by rules, not guesses." },
  { icon: BarChart3, title: "Real progress", text: "Streaks, lessons and quiz scores from your actual activity." },
];

// Screenshots of the real app, taken with demo data, each paired with what that screen does.
const tour = [
  {
    image: "/home/dashboard.png",
    title: "Your learning at a glance",
    text: "The dashboard shows your enrolled courses, lessons completed, study streak and quiz average, with a chart of this week's study time and your latest AI conversations.",
  },
  {
    image: "/home/course.png",
    title: "Courses with video lessons",
    text: "Every course has a clear outline of modules and lessons. Watch each lesson's video right on the page, tick lessons off as you go and earn a certificate at the end.",
  },
  {
    image: "/home/tutor.png",
    title: "An AI tutor that explains",
    text: "Ask anything and get step-by-step answers with code examples and maths. Turn on Socratic mode and the tutor guides you to the answer instead of giving it away.",
  },
  {
    image: "/home/gradebook.png",
    title: "Quizzes and a gradebook",
    text: "Take quick checks and final tests for each course. Objective questions are graded automatically, and every attempt is kept in your gradebook.",
  },
];

export default function Landing() {
  return (
    <PublicShell>
      <section className="relative isolate mb-20 overflow-hidden">
        {/* Learners studying together on laptops in a library: online learning at a glance. Photo: Unsplash. */}
        <img
          src="/home/hero-2000.jpg"
          srcSet="/home/hero-1000.jpg 1000w, /home/hero-2000.jpg 2000w"
          sizes="100vw"
          alt=""
          fetchPriority="high"
          className="absolute inset-0 -z-10 h-full w-full object-cover object-[50%_80%]"
        />
        <div className="absolute inset-0 -z-10 bg-linear-to-br from-navy-900/85 via-navy-900/65 to-brand-700/55" />
        <div className="mx-auto max-w-6xl px-6 py-24 text-center sm:py-32">
          <span className="rounded-full bg-white/10 px-3 py-1 text-xs font-medium text-white ring-1 ring-white/25 backdrop-blur-sm">AI-powered learning platform</span>
          <h1 className="mx-auto mt-6 max-w-3xl text-4xl font-semibold leading-tight text-white sm:text-6xl">
            Learn Smarter. <span className="bg-linear-to-r from-brand-200 to-violet-300 bg-clip-text text-transparent">Grow Faster.</span> Achieve More.
          </h1>
          <p className="mx-auto mt-5 max-w-xl text-lg text-slate-200">Personal AI tutoring, interactive courses and progress tracking for students, professionals and self-learners.</p>
          <div className="mt-8 flex flex-wrap justify-center gap-3">
            <Link to="/register" className="btn-primary h-12 px-6 text-base">Start learning free</Link>
            <Link to="/login" className="btn h-12 bg-white/10 px-6 text-base text-white ring-1 ring-white/30 backdrop-blur-sm hover:bg-white/20">I have an account</Link>
          </div>
        </div>
      </section>

      <section className="mx-auto max-w-6xl px-6 pb-20">
        <h2 className="text-center text-2xl font-semibold text-navy-900 dark:text-white sm:text-3xl">See EduMind in action</h2>
        <p className="mx-auto mt-2 max-w-xl text-center text-slate-500">A quick tour of the app, and a sample lesson exactly as students see it.</p>
        <div className="mt-8 grid gap-6 lg:grid-cols-2">
          <figure>
            <video
              className="aspect-video w-full rounded-xl bg-slate-900 shadow-card"
              // #t skips the recording's first frames, where the app is still loading.
              src="/home/tour.webm#t=4"
              poster="/home/dashboard.png"
              controls
              muted
              playsInline
              preload="metadata"
              aria-label="Tour of the EduMind dashboard, courses, AI tutor and gradebook"
            />
            <figcaption className="mt-2 text-sm text-slate-500">App tour: dashboard, courses, AI tutor and gradebook.</figcaption>
          </figure>
          <figure>
            <LessonVideo videoId="Sg4GMVMdOPo" title="Setting up Python and your first program" />
            <figcaption className="-mt-3 text-sm text-slate-500">Sample lesson from “Python Programming from Scratch”.</figcaption>
          </figure>
        </div>
      </section>

      <CatalogTeaser />

      <section className="mx-auto max-w-6xl space-y-16 px-6 pb-24">
        <h2 className="text-center text-2xl font-semibold text-navy-900 dark:text-white sm:text-3xl">How EduMind works</h2>
        {tour.map(({ image, title, text }, i) => (
          <div key={title} className="grid items-center gap-8 lg:grid-cols-5">
            <img
              src={image}
              alt={`EduMind screen: ${title}`}
              loading="lazy"
              width={1440}
              height={900}
              className={`h-auto w-full rounded-xl border border-slate-200 shadow-card dark:border-white/10 lg:col-span-3 ${i % 2 ? "lg:order-2" : ""}`}
            />
            <div className="lg:col-span-2">
              <h3 className="text-xl font-semibold text-navy-900 dark:text-white">{title}</h3>
              <p className="mt-2 text-slate-500">{text}</p>
            </div>
          </div>
        ))}
      </section>

      <section className="mx-auto grid max-w-6xl gap-4 px-6 pb-24 sm:grid-cols-2 lg:grid-cols-4">
        {features.map(({ icon: Icon, title, text }) => (
          <div key={title} className="card p-6">
            <div className="mb-4 grid h-10 w-10 place-items-center rounded-xl bg-brand-50 text-brand-600 dark:bg-brand-500/10"><Icon className="h-5 w-5" /></div>
            <h3 className="font-semibold">{title}</h3>
            <p className="mt-1 text-sm text-slate-500">{text}</p>
          </div>
        ))}
      </section>
    </PublicShell>
  );
}
