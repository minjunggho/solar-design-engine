"use client";
import { CheckCircle, Info, XCircle } from "lucide-react";
import { useToastStore } from "@/store/toastStore";
import { cn } from "@/lib/utils";

const icons = {
  success: <CheckCircle size={18} />,
  error: <XCircle size={18} />,
  info: <Info size={18} />,
};

const styles = {
  success: "bg-green-600",
  error: "bg-red-600",
  info: "bg-navy",
};

export function Toaster() {
  const { toasts, remove } = useToastStore();
  return (
    <div className="fixed right-4 top-4 z-[100] flex flex-col gap-2">
      {toasts.map((t) => (
        <div
          key={t.id}
          onClick={() => remove(t.id)}
          className={cn(
            "flex cursor-pointer items-center gap-2 rounded-lg px-4 py-3 text-sm text-white shadow-lg",
            styles[t.type]
          )}
        >
          {icons[t.type]}
          <span>{t.message}</span>
        </div>
      ))}
    </div>
  );
}
