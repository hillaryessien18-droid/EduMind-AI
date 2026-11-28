import { Award, Link2, Printer, ShieldCheck } from "lucide-react";
import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import Logo from "../components/layout/Logo";
import { ErrorState, Spinner } from "../components/ui/States";
import { useAuth } from "../context/AuthContext";
import { api, errorMessage } from "../lib/api";
import { formatDuration } from "../lib/format";
import type { Certificate } from "../lib/types";

/** Printable certificate of completion. Public, so the link doubles as proof that the certificate is genuine. */
export default function CertificatePage() {
  const { code = "" } = useParams();
  const { user } = useAuth();
  const [cert, setCert] = useState<Certificate | null>(null);
  const [error, setError] = useState("");
  const [copied, setCopied] = useState(false);

  useEffect(() => {
    api.get<Certificate>(`/certificates/${encodeURIComponent(code)}/`)
      .then((r) => setCert(r.data))
      .catch((e) => setError(errorMessage(e, "Certificate not found.")));
  }, [code]);

  const copyLink = async () => {
    try {
      await navigator.clipboard.writeText(window.location.href);
      setCopied(true);
    } catch { /* clipboard blocked: the URL is still in the address bar */ }
  };

  const issued = cert && new Date(cert.issued_at).toLocaleDateString(undefined, { day: "numeric", month: "long", year: "numeric" });

  return (
    <div className="min-h-screen bg-slate-100 px-4 py-8 dark:bg-navy-900 print:bg-white print:p-0">
      <style>{"@page { size: A4 landscape; margin: 0; }"}</style>
      <div className="mx-auto max-w-4xl">
        <div className="mb-6 flex flex-wrap items-center justify-between gap-3 print:hidden">
          <Link to={user ? "/dashboard" : "/"} className="btn-ghost">← {user ? "Back to dashboard" : "EduMind AI home"}</Link>
          {cert && (
            <div className="flex gap-2">
              <button className="btn-soft" onClick={copyLink}><Link2 className="mr-1 h-4 w-4" aria-hidden />{copied ? "Link copied" : "Copy link"}</button>
              <button className="btn-primary" onClick={() => window.print()}><Printer className="mr-1 h-4 w-4" aria-hidden />Print / save as PDF</button>
            </div>
          )}
        </div>

        {error && <ErrorState message={error} />}
        {!cert && !error && <div className="grid place-items-center py-24"><Spinner label="Loading certificate" /></div>}

        {cert && (
          <>
            <article className="relative overflow-hidden rounded-2xl bg-white p-3 text-slate-900 shadow-card print:rounded-none print:shadow-none">
              <div className="rounded-xl border-[3px] border-double border-amber-400 px-6 py-10 text-center sm:px-14 sm:py-14">
                <div className="flex items-center justify-center gap-2 text-lg font-semibold text-navy-900"><Logo className="h-8 w-8" /> EduMind AI</div>
                <p className="mt-8 text-xs font-semibold uppercase tracking-[0.35em] text-amber-600">Certificate of Completion</p>
                <p className="mt-6 text-sm text-slate-500">This certifies that</p>
                <h1 className="mt-2 font-serif text-4xl font-semibold text-navy-900 sm:text-5xl">{cert.student_name}</h1>
                <p className="mt-4 text-sm text-slate-500">has successfully completed every lesson of the course</p>
                <h2 className="mx-auto mt-2 max-w-2xl text-2xl font-semibold text-brand-700">{cert.course_title}</h2>
                {!!(cert.class_hours || cert.duration_weeks) && (
                  <p className="mt-3 text-sm text-slate-500">
                    {[cert.class_hours && `${cert.class_hours} hours of live online classes`, cert.duration_weeks && formatDuration(cert.duration_weeks)]
                      .filter(Boolean).join(" · ")}
                  </p>
                )}

                <div className="mt-12 grid items-end gap-8 sm:grid-cols-3">
                  <div>
                    <p className="border-b border-slate-300 pb-1 font-serif text-lg">{cert.instructor_name}</p>
                    <p className="mt-1 text-xs uppercase tracking-wide text-slate-500">Course tutor</p>
                  </div>
                  <Award className="mx-auto h-16 w-16 text-amber-500" aria-hidden />
                  <div>
                    <p className="border-b border-slate-300 pb-1 text-lg">{issued}</p>
                    <p className="mt-1 text-xs uppercase tracking-wide text-slate-500">Date issued</p>
                  </div>
                </div>
                <p className="mt-10 text-xs text-slate-400">Certificate ID {cert.code} · Verify at {window.location.origin}/certificates/{cert.code}</p>
              </div>
            </article>
            <p className="mt-4 flex items-center justify-center gap-2 text-sm text-slate-500 print:hidden">
              <ShieldCheck className="h-4 w-4 text-emerald-500" aria-hidden />
              Verified: this certificate was issued by EduMind AI.
            </p>
          </>
        )}
      </div>
    </div>
  );
}
