import { Eye, EyeOff } from "lucide-react";
import { useEffect, useState, type InputHTMLAttributes } from "react";

type Props = Omit<InputHTMLAttributes<HTMLInputElement>, "type"> & {
  /** Switches the field to visible text (e.g. after a failed sign-in) so the user can check what they typed. */
  reveal?: boolean;
};

/** Password field with a show/hide toggle. */
export default function PasswordInput({ reveal = false, className = "", ...props }: Props) {
  const [visible, setVisible] = useState(reveal);
  useEffect(() => { if (reveal) setVisible(true); }, [reveal]);

  return (
    <div className="relative mt-1">
      <input {...props} type={visible ? "text" : "password"} className={`input pr-10 ${className}`} />
      <button
        type="button"
        onClick={() => setVisible((v) => !v)}
        className="absolute inset-y-0 right-0 grid w-10 place-items-center text-slate-400 hover:text-slate-600 dark:hover:text-slate-200"
        aria-label={visible ? "Hide password" : "Show password"}
        aria-pressed={visible}
      >
        {visible ? <EyeOff className="h-4 w-4" aria-hidden /> : <Eye className="h-4 w-4" aria-hidden />}
      </button>
    </div>
  );
}
