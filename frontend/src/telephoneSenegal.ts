const REGEX_SENEGAL =
  /^(?:(?:\+|00)221[\s.-]?)?(?<prefix>30|33|70|75|76|77|78)[\s.-]?(?<p1>\d{3})[\s.-]?(?<p2>\d{2})[\s.-]?(?<p3>\d{2})$/;

const OPERATEURS: Record<string, { operateur: string; type: "Mobile" | "Fixe" }> = {
  "77": { operateur: "Orange", type: "Mobile" },
  "78": { operateur: "Orange", type: "Mobile" },
  "33": { operateur: "Orange (Sonatel)", type: "Fixe" },
  "76": { operateur: "Yas", type: "Mobile" },
  "70": { operateur: "Expresso", type: "Mobile" },
  "30": { operateur: "Expresso", type: "Fixe" },
  "75": { operateur: "Promobile", type: "Mobile" },
};

export function validerEtFormaterSenegal(numero: string, compact = false) {
  const match = numero.trim().match(REGEX_SENEGAL);
  if (!match || !match.groups) {
    throw new Error(`Numéro sénégalais invalide : '${numero}'`);
  }
  const { prefix, p1, p2, p3 } = match.groups;
  return {
    numero: compact ? `+221${prefix}${p1}${p2}${p3}` : `+221 ${prefix} ${p1} ${p2} ${p3}`,
    ...OPERATEURS[prefix],
  };
}
