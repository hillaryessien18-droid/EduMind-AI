import { CheckCircle2 } from "lucide-react";
import { useEffect, useRef, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import PublicShell from "../components/layout/PublicShell";
import { ErrorState, Spinner } from "../components/ui/States";
import { useAuth } from "../context/AuthContext";
import { api, errorMessage } from "../lib/api";

/** Landing page for the confirmation link emailed at registration. Works signed in or out. */
export default function VerifyEmail() {
  const [params] = useSearchParams();
  const { user, refreshUser } = useAuth();
  const [state, setState] = useState<{ ok: boolean; message: string } | null>(null);
  const sent = useRef(false);

  useEffect(() => {
    if (sent.current) return; // React StrictMode runs effects twice in development.
    sent.current = true;
    api.post<{ detail: string }>("/auth/verify-email/", { uid: params.get("uid"), token: params.get("token") })
      .then((r) => { setState({ ok: true, message: r.data.detail }); return refreshUser(); })
      .catch((e) => setState({ ok: false, message: errorMessage(e) }));
  }, [params, refreshUser]);

  return (
    <PublicShell>
      <div className="mx-auto max-w-md px-6 py-20">
        {!state && <Spinner label="Confirming your email" />}
        {state?.ok && (
          <div className="card p-8 text-center">
            <CheckCircle2 className="mx-auto h-12 w-12 text-emerald-500" aria-hidden />
            <h1 className="mt-4 text-xl font-semibold text-slate-900 dark:text-white">Email confirmed</h1>
            <p className="mt-2 text-sm text-slate-500">{state.message} We've sent a welcome message to your inbox.</p>
            <Link to={user ? "/courses" : "/login"} className="btn-primary mt-6">{user ? "Browse courses" : "Sign in"}</Link>
          </div>
        )}
        {state && !state.ok && (
          <div className="space-y-4">
            <ErrorState title="Email confirmation failed" message={state.message} />
            <p className="text-sm text-slate-500">
              {user
                ? "Use the \"Resend link\" button in the banner at the top of your dashboard to get a fresh link."
                : "Sign in and use the \"Resend link\" button at the top of your dashboard to get a fresh link."}
            </p>
            <Link to={user ? "/dashboard" : "/login"} className="btn-soft">{user ? "Go to dashboard" : "Sign in"}</Link>
          </div>
        )}
      </div>
    </PublicShell>
  );
}
