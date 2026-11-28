import { AlertCircle, Inbox, Loader2 } from "lucide-react";
import { useEffect, type ReactNode } from "react";

export function Spinner({ label = "Loading" }: { label?: string }) {
  return (
    <div role="status" className="flex items-center gap-2 text-sm text-slate-500">
      <Loader2 className="h-5 w-5 animate-spin text-brand-500" aria-hidden />
      <span>{label}…</span>
    </div>
  );
}

export function EmptyState({ title, description, action }: { title: string; description?: string; action?: ReactNode }) {
  return (
    <div className="flex flex-col items-center justify-center rounded-2xl border border-dashed border-slate-200 px-6 py-16 text-center dark:border-white/10">
      <div className="mb-3 grid h-12 w-12 place-items-center rounded-full bg-brand-50 text-brand-500 dark:bg-brand-500/10">
        <Inbox className="h-6 w-6" aria-hidden />
      </div>
      <h3 className="font-semibold text-slate-900 dark:text-white">{title}</h3>
      {description && <p className="mt-1 max-w-sm text-sm text-slate-500">{description}</p>}
      {action && <div className="mt-4">{action}</div>}
    </div>
  );
}

/** A short "Failed" headline with the explanation of what went wrong beneath it. */
export function ErrorState({ message, title = "Failed", onRetry }: { message: string; title?: string; onRetry?: () => void }) {
  return (
    <div role="alert" className="flex items-start gap-3 rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-700 dark:border-red-500/30 dark:bg-red-500/10 dark:text-red-300">
      <AlertCircle className="mt-0.5 h-5 w-5 shrink-0" aria-hidden />
      <div className="flex-1">
        <p className="font-semibold">{title}</p>
        <p className="mt-0.5 text-red-600/90 dark:text-red-300/90">{message}</p>
      </div>
      {onRetry && <button className="font-medium underline" onClick={onRetry}>Retry</button>}
    </div>
  );
}

export interface ToastMessage { message: string; error?: boolean }

export function Toast({ message, error = false, onClose }: ToastMessage & { onClose: () => void }) {
  useEffect(() => {
    // Errors stay up longer so the explanation can actually be read.
    const t = setTimeout(onClose, error ? 9000 : 4000);
    return () => clearTimeout(t);
  }, [message, error, onClose]);
  return (
    <div role={error ? "alert" : "status"} className={`fixed bottom-6 right-6 z-50 flex max-w-sm items-start gap-3 rounded-xl px-4 py-3 text-sm text-white shadow-lg ${error ? "bg-red-700" : "bg-slate-900"}`}>
      {error && <AlertCircle className="mt-0.5 h-5 w-5 shrink-0" aria-hidden />}
      <div className="flex-1">
        {error ? <><p className="font-semibold">Failed</p><p className="mt-0.5 text-red-50/90">{message}</p></> : message}
      </div>
      <button onClick={onClose} className="text-white/60 hover:text-white" aria-label="Dismiss">✕</button>
    </div>
  );
}
