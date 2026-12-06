import React, { useMemo, useState } from "react";
import { validerEtFormaterSenegal } from "./telephoneSenegal";

const STYLES: Record<string, { label: string; cls: string }> = {
  "77": { label: "Orange", cls: "bg-orange-100 text-orange-800 border-orange-300" },
  "78": { label: "Orange", cls: "bg-orange-100 text-orange-800 border-orange-300" },
  "33": { label: "Sonatel Fixe", cls: "bg-orange-50 text-orange-700 border-orange-200" },
  "76": { label: "Yas", cls: "bg-yellow-100 text-yellow-800 border-yellow-300" },
  "70": { label: "Expresso", cls: "bg-purple-100 text-purple-800 border-purple-300" },
  "30": { label: "Expresso Fixe", cls: "bg-purple-50 text-purple-700 border-purple-200" },
  "75": { label: "Promobile", cls: "bg-emerald-100 text-emerald-800 border-emerald-300" },
};

function formaterVisuel(saisie: string): string {
  let c = saisie.replace(/\D/g, "");
  if (c.startsWith("00221")) c = c.slice(5);
  else if (c.startsWith("221") && c.length > 9) c = c.slice(3);
  c = c.slice(0, 9);
  return [c.slice(0, 2), c.slice(2, 5), c.slice(5, 7), c.slice(7, 9)].filter(Boolean).join(" ");
}

export const SenegalPhoneInput: React.FC<{
  label?: string;
  onChange?: (val: string | null) => void;
}> = ({ label = "Téléphone", onChange }) => {
  const [saisie, setSaisie] = useState("");

  const badge = useMemo(() => {
    const c = saisie.replace(/\D/g, "");
    return c.length >= 2 ? STYLES[c.slice(0, 2)] ?? null : null;
  }, [saisie]);

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const visuel = formaterVisuel(e.target.value);
    setSaisie(visuel);
    try {
      onChange?.(validerEtFormaterSenegal(visuel, false).numero);
    } catch {
      onChange?.(null);
    }
  };

  return (
    <div>
      {label && <label className="mb-1 block text-xs font-medium text-slate-700">{label}</label>}
      <div className="flex items-center rounded-lg border border-slate-300 bg-white px-2.5 py-1.5 focus-within:border-emerald-600 focus-within:ring-1 focus-within:ring-emerald-600">
        <span className="mr-2 select-none text-xs font-semibold text-slate-500">🇸🇳 +221</span>
        <input
          type="tel"
          value={saisie}
          onChange={handleChange}
          placeholder="77 554 41 91"
          className="w-full text-sm outline-none"
        />
        {badge && (
          <span className={`ml-2 shrink-0 rounded-full border px-2 py-0.5 text-[11px] font-semibold ${badge.cls}`}>
            {badge.label}
          </span>
        )}
      </div>
    </div>
  );
};
