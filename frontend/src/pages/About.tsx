import {
  Award, BarChart3, Bot, BookOpen, CheckCircle2, Clock, GraduationCap, Lock, MessageSquareText, Moon, PenTool, ShieldCheck, UserPlus,
} from "lucide-react";
import { useEffect, type ReactNode } from "react";
import { Link, useLocation } from "react-router-dom";
import PublicShell from "../components/layout/PublicShell";
import { useAuth } from "../context/AuthContext";

const steps = [
  { icon: UserPlus, title: "Create a free account", text: "Sign up as a learner, or as a tutor if you want to teach." },
  { icon: BookOpen, title: "Enroll in a course", text: "Pick a course and work through its modules and lessons at your own pace, alongside live online classes." },
  { icon: Bot, title: "Ask the AI tutor", text: "Stuck on something? Get a step-by-step explanation, a hint, or a guided Socratic walkthrough." },
  { icon: BarChart3, title: "Track your progress", text: "Your dashboard shows completed lessons, study time, streaks and quiz scores from what you actually did." },
];

const features = [
  { icon: Bot, title: "AI personal tutor", text: "Streaming answers with formatted maths and code, conversation history, suggested follow-up questions and a Socratic mode that guides you instead of telling you." },
  { icon: BookOpen, title: "Structured courses", text: "Every course has a clear outline of modules and lessons, plus the number of live class hours and how many weeks it takes to finish." },
  { icon: CheckCircle2, title: "Fairly graded quizzes", text: "Multiple choice, true/false and short-answer questions are graded by fixed rules, and every attempt is kept in your gradebook." },
  { icon: BarChart3, title: "Real progress dashboard", text: "Enrolled courses, completed lessons, study minutes, day streak, quiz average and a weekly activity chart." },
  { icon: Award, title: "Certificates of completion", text: "Finish every lesson in a course and receive a certificate with a unique ID that you can print, save as PDF and share. Anyone can check it is genuine." },
  { icon: PenTool, title: "Tools for tutors", text: "Create courses with cover images, organise modules and lessons, import a course from JSON, manage categories and publish when ready." },
  { icon: GraduationCap, title: "Meet your tutor", text: "Every course page introduces its tutor: their expertise, background, published courses and how many students they've taught so far." },
  { icon: Moon, title: "Comfortable anywhere", text: "Light and dark mode, and a layout that works on phones, tablets and desktops." },
];

const roadmap = [
  { phase: 2, items: ["AI course generator", "Adaptive learning", "AI-generated quizzes", "Progress analytics"] },
  { phase: 3, items: ["Learn from your own documents", "Flashcards with spaced repetition", "Voice tutor", "Study planner"] },
  { phase: 4, items: ["Tutor and admin dashboards", "Notifications", "Email verification and password reset"] },
];

const faqs: { q: string; a: ReactNode }[] = [
  {
    q: "What is EduMind AI?",
    a: "An online learning platform that combines structured courses with a personal AI tutor. You learn from course lessons and live online classes, ask the tutor whenever you get stuck, and see your real progress on your dashboard.",
  },
  {
    q: "Do I have to pay to enroll?",
    a: "Not at the moment. Online payments aren't built yet, so enrolling in any published course is currently free. The prices shown on courses are their list prices.",
  },
  {
    q: "How long does a course take?",
    a: "Each course shows its total hours of live online classes and how many weeks (and roughly how many months) it takes to complete. Its outline also lists every module and lesson with an estimated study time, so you can plan ahead.",
  },
  {
    q: "Do I get a certificate?",
    a: "Yes. When you complete every lesson in a course, a certificate of completion is issued automatically. It shows your name, the course, its tutor and the date, and has a unique certificate ID. Open it from the course page or your dashboard to print it or save it as a PDF, and share its link so others can verify it.",
  },
  {
    q: "Who are the tutors?",
    a: "Each course page has an \"About the tutor\" section with the tutor's area of expertise, a short bio, how many courses they've published and how many students they've taught so far.",
  },
  {
    q: "How does the AI tutor help me learn?",
    a: "It explains topics step by step at your level and offers a hint before giving a full answer. Turn on Socratic mode and it will guide you with questions until you reach the answer yourself. Like any AI, it can occasionally be wrong, so double-check anything important.",
  },
  {
    q: "What information does the AI see?",
    a: "Only the text of your conversation with the tutor. Your name, email address and account details are never sent to the AI provider, and your conversations are visible only to you.",
  },
  {
    q: "How is my progress calculated?",
    a: "From your real activity: lessons you mark complete, time spent on lessons, days you study in a row and your quiz results. Nothing on the dashboard is a placeholder number.",
  },
  {
    q: "How are quizzes graded?",
    a: "By fixed rules, not by AI guesses: each answer is checked against the correct option or accepted answers, so the same answers always get the same score. Correct answers are never revealed before you submit.",
  },
  {
    q: "Can I teach on EduMind?",
    a: <>Yes. Choose <b>Teach</b> when you create your account. Tutors can create and publish their own courses, build modules and lessons, and manage categories. Tutors can only edit their own courses.</>,
  },
  {
    q: "I forgot my password. What can I do?",
    a: "Password reset by email isn't available yet (it's on the roadmap). Until then, please contact the site administrator to regain access. When signing in, you can use the eye button to check what you typed.",
  },
  {
    q: "Can I delete my account?",
    a: <>Yes. Go to <b>Profile &amp; settings</b> and choose <b>Delete my account</b>. This permanently removes your account and your learning data, including progress, quiz attempts and tutor conversations.</>,
  },
];

const privacy = [
  "Passwords are stored using Django's secure password hashing and must pass strength checks.",
  "Sign-in uses short-lived access tokens with rotating refresh tokens; logging out revokes your session.",
  "Permissions are enforced on the server: you only ever see your own progress, quiz attempts and conversations.",
  "The AI provider key stays on the server, and AI requests are rate-limited to prevent abuse.",
  "Uploads are limited to JPEG, PNG or WebP images up to 5 MB.",
];

function Section({ id, title, intro, children }: { id: string; title: string; intro?: string; children: ReactNode }) {
  return (
    <section id={id} className="scroll-mt-6 border-t border-slate-100 py-14 dark:border-white/5">
      <h2 className="text-2xl font-semibold text-navy-900 dark:text-white">{title}</h2>
      {intro && <p className="mt-2 max-w-2xl text-slate-500">{intro}</p>}
      <div className="mt-8">{children}</div>
    </section>
  );
}

export default function About() {
  const { user } = useAuth();
  const { hash } = useLocation();

  // React Router doesn't scroll to #anchors by itself.
  useEffect(() => {
    if (hash) document.getElementById(hash.slice(1))?.scrollIntoView();
    else window.scrollTo(0, 0);
  }, [hash]);

  return (
    <PublicShell>
      <div className="mx-auto max-w-6xl px-6">
        <section id="about" className="pb-14 pt-10">
          <span className="rounded-full bg-brand-50 px-3 py-1 text-xs font-medium text-brand-700 dark:bg-brand-500/10 dark:text-brand-200">About EduMind AI</span>
          <h1 className="mt-5 max-w-3xl text-4xl font-semibold leading-tight text-navy-900 dark:text-white">
            A learning platform with a tutor that's always there when you get stuck.
          </h1>
          <div className="mt-6 grid gap-6 text-slate-600 dark:text-slate-300 lg:grid-cols-2">
            <p>
              Self-learners rarely lack content. What they lack is someone to ask when a concept doesn't click, and an honest
              picture of whether they're actually making progress. EduMind AI brings both together: structured courses taught
              by tutors, a personal AI tutor that explains things at your level, and progress tracking built from your real activity.
            </p>
            <p>
              It's built for students, working professionals and anyone teaching themselves something new, and for tutors
              who want a simple way to publish courses. Our goal is simple: <b>learn smarter, grow faster, achieve more.</b>
            </p>
          </div>
        </section>

        <Section id="how-it-works" title="How it works" intro="Four steps from sign-up to seeing your progress.">
          <ol className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            {steps.map(({ icon: Icon, title, text }, i) => (
              <li key={title} className="card p-6">
                <div className="flex items-center gap-3">
                  <span className="grid h-10 w-10 place-items-center rounded-xl bg-brand-50 text-brand-600 dark:bg-brand-500/10"><Icon className="h-5 w-5" aria-hidden /></span>
                  <span className="text-xs font-semibold uppercase tracking-wide text-slate-400">Step {i + 1}</span>
                </div>
                <h3 className="mt-4 font-semibold">{title}</h3>
                <p className="mt-1 text-sm text-slate-500">{text}</p>
              </li>
            ))}
          </ol>
        </Section>

        <Section id="features" title="What you can do today" intro="Everything below is built and working now.">
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {features.map(({ icon: Icon, title, text }) => (
              <div key={title} className="card p-6">
                <span className="grid h-10 w-10 place-items-center rounded-xl bg-brand-50 text-brand-600 dark:bg-brand-500/10"><Icon className="h-5 w-5" aria-hidden /></span>
                <h3 className="mt-4 font-semibold">{title}</h3>
                <p className="mt-1 text-sm text-slate-500">{text}</p>
              </div>
            ))}
          </div>
        </Section>

        <Section id="audiences" title="Who it's for">
          <div className="grid gap-4 lg:grid-cols-2">
            <Audience icon={GraduationCap} title="For learners" points={[
              "Browse courses by category and see each course's full outline before you start",
              "Know the live class hours and number of weeks up front",
              "Get unstuck any time with the AI tutor",
              "Test yourself with quizzes and keep every result in your gradebook",
              "Earn a shareable certificate for every course you complete",
            ]} />
            <Audience icon={PenTool} title="For tutors" points={[
              "Create courses with a cover image, price and schedule",
              "Organise content into modules and lessons written in Markdown",
              "Import a ready-made course from a JSON file",
              "Publish when you're ready, and unpublish at any time",
              "See how many students you've taught so far on your dashboard",
            ]} />
          </div>
        </Section>

        <Section id="roadmap" title="Roadmap" intro="These features are planned but not available yet. Their pages in the app are labelled as coming soon.">
          <div className="grid gap-4 lg:grid-cols-3">
            {roadmap.map(({ phase, items }) => (
              <div key={phase} className="card p-6">
                <p className="flex items-center gap-2 text-sm font-semibold text-amber-600"><Clock className="h-4 w-4" aria-hidden /> Phase {phase}</p>
                <ul className="mt-3 space-y-1.5 text-sm text-slate-600 dark:text-slate-300">
                  {items.map((item) => <li key={item}>• {item}</li>)}
                </ul>
              </div>
            ))}
          </div>
        </Section>

        <Section id="privacy" title="Privacy & security" intro="Your learning data is yours. Here's how we protect it.">
          <div className="card p-6">
            <ul className="space-y-3 text-sm text-slate-600 dark:text-slate-300">
              {privacy.map((p) => (
                <li key={p} className="flex gap-3"><ShieldCheck className="mt-0.5 h-4 w-4 shrink-0 text-emerald-500" aria-hidden />{p}</li>
              ))}
              <li className="flex gap-3"><Lock className="mt-0.5 h-4 w-4 shrink-0 text-emerald-500" aria-hidden />Only the text of your tutor conversations is sent to the AI provider, never your name or email.</li>
            </ul>
          </div>
        </Section>

        <Section id="faq" title="Frequently asked questions">
          <div className="divide-y divide-slate-200 rounded-2xl border border-slate-200 dark:divide-white/10 dark:border-white/10">
            {faqs.map(({ q, a }) => (
              <details key={q} className="group p-5">
                <summary className="flex cursor-pointer list-none items-center justify-between gap-4 font-medium text-slate-900 dark:text-white">
                  {q}
                  <span className="text-slate-400 transition group-open:rotate-45" aria-hidden>+</span>
                </summary>
                <p className="mt-3 text-sm leading-relaxed text-slate-600 dark:text-slate-300">{a}</p>
              </details>
            ))}
          </div>
        </Section>

        <section className="mb-16 rounded-3xl bg-gradient-to-br from-navy-900 via-navy-700 to-brand-700 px-8 py-12 text-center text-white">
          <MessageSquareText className="mx-auto h-8 w-8 text-brand-200" aria-hidden />
          <h2 className="mt-4 text-2xl font-semibold">{user ? "Pick up where you left off" : "Ready to start learning?"}</h2>
          <p className="mx-auto mt-2 max-w-md text-brand-100/80">
            {user ? "Your courses, progress and tutor conversations are waiting on your dashboard." : "Create a free account and enroll in your first course in minutes."}
          </p>
          <Link to={user ? "/dashboard" : "/register"} className="btn mt-6 bg-white text-navy-900 hover:bg-brand-50">
            {user ? "Go to dashboard" : "Get started free"}
          </Link>
        </section>
      </div>
    </PublicShell>
  );
}

function Audience({ icon: Icon, title, points }: { icon: typeof BookOpen; title: string; points: string[] }) {
  return (
    <div className="card p-6">
      <h3 className="flex items-center gap-2 font-semibold"><Icon className="h-5 w-5 text-brand-600" aria-hidden /> {title}</h3>
      <ul className="mt-4 space-y-2 text-sm text-slate-600 dark:text-slate-300">
        {points.map((p) => <li key={p} className="flex gap-2"><CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-brand-500" aria-hidden />{p}</li>)}
      </ul>
    </div>
  );
}
