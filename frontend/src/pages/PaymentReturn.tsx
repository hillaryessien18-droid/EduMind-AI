import { CheckCircle2 } from "lucide-react";
import { useEffect, useRef, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { ErrorState, Spinner } from "../components/ui/States";
import { useAuth } from "../context/AuthContext";
import { api, errorMessage } from "../lib/api";
import type { Payment } from "../lib/types";

/** Flutterwave and PayPal send the student back here; the server then confirms the payment
 * with the gateway itself before enrolling them. */
export default function PaymentReturn() {
  const [params] = useSearchParams();
  const { user } = useAuth();
  const reference = params.get("reference") ?? "";
  const cancelled = params.get("cancelled") === "1" || params.get("status") === "cancelled";
  const [payment, setPayment] = useState<Payment | null>(null);
  const [error, setError] = useState("");
  const sent = useRef(false);

  useEffect(() => {
    if (sent.current) return;
    sent.current = true;
    api.post<Payment>(`/payments/${reference}/verify/`, cancelled ? { cancelled: true } : {})
      .then((r) => setPayment(r.data))
      .catch((e) => setError(errorMessage(e)));
  }, [reference, cancelled]);

  const courseLink = payment?.course ? `/courses/${payment.course}` : "/courses";

  return (
    <div className="mx-auto max-w-lg py-10">
      {!payment && !error && <Spinner label="Confirming your payment" />}
      {error && (
        <div className="space-y-4">
          <ErrorState title="Payment check failed" message={error} />
          <p className="text-sm text-slate-500">
            If money left your account, don't pay again. Your payment reference is <b className="font-mono">{reference}</b>. Refresh this page in a minute, or contact support with that reference.
          </p>
          <Link to="/courses" className="btn-soft">Back to courses</Link>
        </div>
      )}
      {payment?.status === "successful" && (
        <div className="card p-8 text-center">
          <CheckCircle2 className="mx-auto h-12 w-12 text-emerald-500" aria-hidden />
          <h1 className="mt-4 text-xl font-semibold text-slate-900 dark:text-white">Payment confirmed. You're enrolled!</h1>
          <p className="mt-2 text-sm text-slate-500">
            {payment.currency} {payment.amount} for <b>{payment.course_title}</b> via {payment.provider_display}. A receipt has been sent to <b>{user?.email}</b>.
          </p>
          <p className="mt-1 font-mono text-xs text-slate-400">Reference {payment.reference}</p>
          <Link to={courseLink} className="btn-primary mt-6">Start learning</Link>
        </div>
      )}
      {payment && payment.status === "failed" && (
        <div className="space-y-4">
          <ErrorState
            title={cancelled ? "Payment cancelled" : "Payment failed"}
            message={cancelled
              ? "You left the checkout before paying, so nothing was charged and you aren't enrolled yet."
              : "The payment provider didn't confirm this payment, so you weren't charged and aren't enrolled. This usually means the card was declined, the checkout was closed early, or the amount didn't go through. You can try again with the same or a different method."}
          />
          <Link to={courseLink} className="btn-primary">Try again</Link>
        </div>
      )}
      {payment && (payment.status === "pending" || payment.status === "awaiting_review") && (
        <div className="card p-6">
          <h1 className="font-semibold text-slate-900 dark:text-white">Payment still processing</h1>
          <p className="mt-2 text-sm text-slate-500">
            We haven't received confirmation yet. We'll email <b>{user?.email}</b> as soon as it arrives. Please don't pay again in the meantime.
          </p>
          <Link to={courseLink} className="btn-soft mt-4">Back to the course</Link>
        </div>
      )}
    </div>
  );
}
