import re

pattern = re.compile(
    r"^(?:(?:\+|00)221[\s.-]?)?"
    r"(?P<prefix>30|33|70|75|76|77|78)[\s.-]?"
    r"(?P<p1>\d{3})[\s.-]?"
    r"(?P<p2>\d{2})[\s.-]?"
    r"(?P<p3>\d{2})$"
)

OPERATEURS = {
    "77": ("Orange", "Mobile"),
    "78": ("Orange", "Mobile"),
    "33": ("Orange (Sonatel)", "Fixe"),
    "76": ("Yas (ex-Free)", "Mobile"),
    "70": ("Expresso", "Mobile"),
    "30": ("Expresso", "Fixe"),
    "75": ("Promobile", "Mobile"),
}

PREFIXES_PAR_SERVICE = {
    "orange": {"77", "78"},
    "orange_money": {"77", "78"},
    "yas": {"76"},
    "free": {"76"},
    "mixx": {"76"},
    "expresso": {"70"},
    "emoney": {"70"},
    "promobile": {"75"},
    "wave": {"70", "75", "76", "77", "78"},
}


def valider_et_formater_senegal(
    numero: str,
    compact: bool = False,
    mobile_uniquement: bool = False,
    operateur_requis: str | None = None,
) -> dict[str, str]:
    if not isinstance(numero, str):
        raise ValueError("Le numéro de téléphone doit être une chaîne de caractères.")

    match = pattern.match(numero.strip())
    if not match:
        raise ValueError(f"Numéro de téléphone sénégalais invalide : '{numero}'")

    prefix = match.group("prefix")
    operateur, type_ligne = OPERATEURS[prefix]

    if mobile_uniquement and type_ligne != "Mobile":
        raise ValueError(f"Un numéro mobile est requis (numéro fixe {prefix} détecté).")

    if operateur_requis:
        cle = operateur_requis.lower().strip()
        if cle not in PREFIXES_PAR_SERVICE:
            raise ValueError(f"Service ou opérateur inconnu : '{operateur_requis}'")
        prefixes_valides = PREFIXES_PAR_SERVICE[cle]
        if prefix not in prefixes_valides:
            attendus = ", ".join(sorted(prefixes_valides))
            raise ValueError(
                f"Numéro incompatible avec {operateur_requis} : préfixe '{prefix}' (attendu : {attendus})."
            )

    groupes = (prefix, match.group("p1"), match.group("p2"), match.group("p3"))
    numero_formate = "+221" + "".join(groupes) if compact else "+221 " + " ".join(groupes)

    return {"numero": numero_formate, "operateur": operateur, "type": type_ligne}
