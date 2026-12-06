const API_URL = import.meta.env.VITE_API_URL || "/api";

export interface EleveCM2 {
  id: number;
  matricule?: string | null;
  prenom: string;
  nom: string;
  sexe: "M" | "F";
  phone?: string | null;
  lc_comprehension: number;
  lc_ressources: number;
  lc_production: number;
  maths_ressources: number;
  maths_problemes: number;
  esvs_dm: number;
  esvs_edd: number;
  epsa_dessin: number;
  epsa_recitation: number;
  epsa_eps: number;
  observation: string;
  total_lc: number;
  total_maths: number;
  total_esvs: number;
  total_epsa: number;
  total_general: number;
  moyenne_sur_10: number;
  decision: "Admis" | "Ajourné";
}

function authHeader(token: string, json = true): HeadersInit {
  return json
    ? { Authorization: `Bearer ${token}`, "Content-Type": "application/json" }
    : { Authorization: `Bearer ${token}` };
}

export async function loginApi(username: string, password: string): Promise<string> {
  const res = await fetch(`${API_URL}/auth/login`, {
    method: "POST",
    headers: { "Content-Type": "application/x-www-form-urlencoded" },
    body: new URLSearchParams({ username, password }),
  });
  if (!res.ok) throw new Error((await res.json().catch(() => ({}))).detail || "Échec de connexion.");
  return (await res.json()).access_token;
}

export async function registerApi(username: string, password: string) {
  const res = await fetch(`${API_URL}/auth/register`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ username, password }),
  });
  if (!res.ok) throw new Error((await res.json().catch(() => ({}))).detail || "Échec d'inscription.");
}

export async function listerElevesApi(token: string, q = ""): Promise<EleveCM2[]> {
  const res = await fetch(`${API_URL}/eleves-cm2?recherche=${encodeURIComponent(q)}`, {
    headers: authHeader(token, false),
  });
  if (!res.ok) throw new Error("Session expirée.");
  return res.json();
}

export async function creerEleveApi(token: string, payload: Partial<EleveCM2>) {
  const res = await fetch(`${API_URL}/eleves-cm2`, {
    method: "POST",
    headers: authHeader(token),
    body: JSON.stringify(payload),
  });
  if (!res.ok) throw new Error((await res.json().catch(() => ({}))).detail || "Erreur création.");
}
export async function modifierNotesApi(token: string, id: number, payload: Partial<EleveCM2>) {
  const res = await fetch(`${API_URL}/eleves-cm2/${id}`, {
    method: "PATCH",
    headers: authHeader(token),
    body: JSON.stringify(payload),
  });
  if (!res.ok) throw new Error("Erreur sauvegarde notes.");
}

export async function importerFichierApi(token: string, file: File) {
  const fd = new FormData();
  fd.append("fichier", file);
  const res = await fetch(`${API_URL}/eleves-cm2/import`, {
    method: "POST",
    headers: authHeader(token, false),
    body: fd,
  });
  if (!res.ok) throw new Error((await res.json().catch(() => ({}))).detail || "Erreur import.");
  return res.json();
}

export async function telechargerBlobApi(token: string, endpoint: string, filename: string) {
  const res = await fetch(`${API_URL}${endpoint}`, { headers: authHeader(token, false) });
  if (!res.ok) throw new Error("Impossible de télécharger le fichier.");
  const blob = await res.blob();
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = filename;
  a.click();
  URL.revokeObjectURL(a.href);
}
