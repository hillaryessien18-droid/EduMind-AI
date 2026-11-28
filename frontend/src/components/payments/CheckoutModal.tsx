import { Building2, CreditCard, Wallet } from "lucide-react";
import { useEffect, useState, type FormEvent } from "react";
import { useAuth } from "../../context/AuthContext";
import { api, errorMessage } from "../../lib/api";
import { formatPrice } from "../../lib/format";
import type { Checkout, Course, PaymentOptions, PaymentProvider } from "../../lib/types";
import Modal from "../ui/Modal";
import { ErrorState, Spinner } from "../ui/States";

const METHODS: { id: PaymentProvider; label: string; hint: string; icon: typeof CreditCard; settings: string }[] = [
  { id: "flutterwave", label: "Card, bank or mobile money", hint: "Secure checkout by Flutterwave", icon: CreditCard, settings: "FLUTTERWAVE_SECRET_KEY" },
  { id: "paypal", label: "PayPal", hint: "Pay with your PayPal balance or card", icon: Wallet, settings: "PAYPAL_CLIENT_ID and PAYPAL_CLIENT_SECRET" },
  { id: "bank_transfer", label: "Bank transfer", hint: "Confirmed by our team, usually within one business day", icon: Building2, settings: "BANK_NAME, BANK_ACCOUNT_NAME and BANK_ACCOUNT_NUMBER" },
];

/** Pay for a course. Gateways redirect to their hosted page; bank transfer shows our account
 * details, then collects the sender's name (and optional receipt) for manual review. */
export default function CheckoutModal({ course, onClose, onSubmitted }: {
  course: Course; onClose: () => void; onSubmitted: (message: string) => void;
}) {
  const { user } = useAuth();
  const [options, setOptions] = useState<PaymentOptions | null>(null);
  const [method, setMethod] = useState<PaymentProvider | null>(null);
  const [bank, setBank] = useState<Checkout | null>(null);
  const [payerName, setPayerName] = useState(user ? `${user.first_name} ${user.last_name}`.trim() : "");
  const [proof, setProof] = useState<File | null>(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    api.get<PaymentOptions>("/payments/options/").then((r) => {
      setOptions(r.data);
      setMethod(METHODS.find((m) => r.data.providers[m.id])?.id ?? null);
    }).catch((e) => setError(errorMessage(e)));
  }, []);

  const available = METHODS.filter((m) => options?.providers[m.id]);
  const missing = METHODS.filter((m) => options && !options.providers[m.id]);

  const pay = async () => {
    if (!method) return;
    setBusy(true);
    setError("");
    try {
      const { data } = await api.post<Checkout>("/payments/checkout/", { course: course.id, provider: method });
      if (data.redirect_url) {
        window.location.assign(data.redirect_url); // Off to Flutterwave / PayPal; they send the student back to /payments/return.
        return;
      }
      setBank(data);
    } catch (e) {
      setError(errorMessage(e));
    }
    setBusy(false);
  };

  const submitTransfer = async (e: FormEvent) => {
    e.preventDefault();
    if (!bank) return;
    setBusy(true);
    setError("");
    const form = new FormData();
    form.append("payer_name", payerName);
    if (proof) form.append("proof", proof);
    try {
      await api.post(`/payments/${bank.reference}/bank-transfer/`, form);
      onSubmitted(`Thanks! We'll confirm your transfer and email ${user?.email} once you're enrolled.`);
    } catch (err) {
      setError(errorMessage(err));
      setBusy(false);
    }
  };

  const details = bank?.bank;
  return (
    <Modal
      title={bank ? "Pay by bank transfer" : `Enroll in ${course.title}`}
      onClose={onClose}
      footer={bank ? (
        <>
          <button className="btn-ghost" onClick={onClose}>I'll do it later</button>
          <button className="btn-primary" form="bank-transfer-form" disabled={busy || !payerName.trim()}>
            {busy ? "Sending…" : "I've made the transfer"}
          </button>
        </>
      ) : (
        <>
          <button className="btn-ghost" onClick={onClose}>Cancel</button>
          <button className="btn-primary" onClick={pay} disabled={busy || !method || !user?.email_verified}>
            {busy ? "Please wait…" : `Pay ${formatPrice(course.price)}`}
          </button>
        </>
      )}
    >
      <div className="space-y-4">
        {error && <ErrorState message={error} />}
        {!user?.email_verified && (
          <ErrorState title="Confirm your email first" message={`Open the link we sent to ${user?.email} (or use "Resend link" at the top of the page). We email your receipt and enrollment confirmation there.`} />
        )}

        {!bank && !options && !error && <Spinner label="Loading payment options" />}
        {!bank && options && (
          <>
            <p className="text-sm text-slate-500">
              Total: <b className="text-slate-900 dark:text-white">{formatPrice(course.price)}</b> ({options?.currency}). Your enrollment is confirmed as soon as the payment is, and a receipt is sent to <b>{user?.email}</b>.
            </p>
            <fieldset className="space-y-2">
              <legend className="mb-2 text-sm font-medium text-slate-900 dark:text-white">Choose how to pay</legend>
              {METHODS.map(({ id, label, hint, icon: Icon }) => {
                const on = options.providers[id];
                return (
                  <label key={id} className={`flex items-center gap-3 rounded-xl border p-3 ${!on ? "cursor-not-allowed border-slate-200 opacity-60 dark:border-white/10" : method === id ? "cursor-pointer border-brand-500 bg-brand-50 dark:bg-brand-500/10" : "cursor-pointer border-slate-200 dark:border-white/10"}`}>
                    <input type="radio" name="method" className="sr-only" disabled={!on} checked={method === id} onChange={() => setMethod(id)} />
                    <Icon className="h-5 w-5 shrink-0 text-brand-600" aria-hidden />
                    <span className="flex-1">
                      <span className="block text-sm font-medium text-slate-900 dark:text-white">{label}</span>
                      <span className="block text-xs text-slate-500">{on ? hint : "Not available yet"}</span>
                    </span>
                  </label>
                );
              })}
            </fieldset>
            {available.length === 0 && (
              <ErrorState
                title="Failed: no payment method is switched on"
                message={import.meta.env.DEV
                  ? `The server has no payment keys yet. Add ${missing.map((m) => m.settings).join("; or ")} to backend/.env, then restart the backend.`
                  : "Online payments haven't been set up on this site yet, so this course can't be bought right now. Please check back soon or contact support."}
              />
            )}
          </>
        )}

        {bank && details && (
          <form id="bank-transfer-form" onSubmit={submitTransfer} className="space-y-4">
            <p className="text-sm text-slate-500">
              Transfer exactly <b className="text-slate-900 dark:text-white">{bank.currency} {bank.amount}</b> to the account below. {details.instructions}
            </p>
            <dl className="grid grid-cols-[auto,1fr] gap-x-4 gap-y-1.5 rounded-xl bg-slate-50 p-4 text-sm dark:bg-white/5">
              <dt className="text-slate-500">Bank</dt><dd className="font-medium">{details.bank_name}</dd>
              <dt className="text-slate-500">Account name</dt><dd className="font-medium">{details.account_name}</dd>
              <dt className="text-slate-500">Account number</dt><dd className="font-mono font-medium">{details.account_number}</dd>
              {details.swift_code && <><dt className="text-slate-500">SWIFT / BIC</dt><dd className="font-mono font-medium">{details.swift_code}</dd></>}
              <dt className="text-slate-500">Reference</dt><dd className="font-mono font-semibold text-brand-700 dark:text-brand-200">{bank.reference}</dd>
            </dl>
            <label className="block text-sm font-medium">Name on the sending account
              <input required className="input mt-1" value={payerName} onChange={(e) => setPayerName(e.target.value)} />
            </label>
            <label className="block text-sm font-medium">Receipt or screenshot <span className="font-normal text-slate-400">(optional, speeds up review)</span>
              <input type="file" accept="image/jpeg,image/png,image/webp,application/pdf" className="mt-1 block w-full text-sm"
                onChange={(e) => setProof(e.target.files?.[0] ?? null)} />
            </label>
          </form>
        )}
      </div>
    </Modal>
  );
}
