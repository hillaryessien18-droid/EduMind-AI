import { MailWarning } from "lucide-react";
import { useState } from "react";
import { useAuth } from "../../context/AuthContext";
import { api, errorMessage } from "../../lib/api";

/** Reminds signed-in users to confirm their address; paying and enrolling need it. */
export default function VerifyEmailBanner() {
  const { user, refreshUser } = useAuth();
  const [note, setNote] = useState<{ text: string; error: boolean } | null>(null);
  const [busy, setBusy] = useState(false);
  if (!user || user.email_verified) return null;

  const resend = async () => {
    setBusy(true);
    try {
      const { data } = await api.post<{ detail: string }>("/auth/verify-email/resend/");
      setNote({ text: data.detail, error: false });
    } catch (e) {
      setNote({ text: errorMessage(e), error: true });
      refreshUser(); // In case it was confirmed in another tab.
    } finally {
      setBusy(false);
    }
  };

  return (
    <div role="status" className="flex flex-wrap items-start gap-3 border-b border-amber-200 bg-amber-50 px-4 py-3 text-sm text-amber-900 dark:border-amber-500/30 dark:bg-amber-500/10 dark:text-amber-200 sm:px-6">
      <MailWarning className="mt-0.5 h-5 w-5 shrink-0" aria-hidden />
      <div className="min-w-0 flex-1">
        <p><b>Confirm your email.</b> We sent a link to <b>{user.email}</b>. You'll need it confirmed before you can pay for or enroll in a course.</p>
        {note && (
          <p className={`mt-1 ${note.error ? "text-red-700 dark:text-red-300" : ""}`}>
            {note.error && <b>Failed: </b>}{note.text}
          </p>
        )}
      </div>
      <button className="btn-soft h-8 px-3 text-xs" onClick={resend} disabled={busy}>{busy ? "Sending…" : "Resend link"}</button>
    </div>
  );
}
