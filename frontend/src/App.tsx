import React, { useEffect, useRef, useState } from "react";
import {
  creerEleveApi,
  EleveCM2,
  importerFichierApi,
  listerElevesApi,
  loginApi,
  modifierNotesApi,
  registerApi,
  telechargerBlobApi,
} from "./api";
import { SenegalPhoneInput } from "./SenegalPhoneInput";

export default function App() {
  const [token, setToken] = useState<string | null>(() => localStorage.getItem("cm2_token"));
  const [user, setUser] = useState(() => localStorage.getItem("cm2_user") || "");
  const [modeReg, setModeReg] = useState(false);
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [erreur, setErreur] = useState<string | null>(null);
  const [eleves, setEleves] = useState<EleveCM2[]>([]);
  const [recherche, setRecherche] = useState("");
  const [modalAjout, setModalAjout] = useState(false);
  const [nouveau, setNouveau] = useState({
    matricule: "",
    prenom: "",
    nom: "",
    sexe: "M" as "M" | "F",
    phone: "",
  });
  const [edition, setEdition] = useState<EleveCM2 | null>(null);
  const fileRef = useRef<HTMLInputElement | null>(null);

  const charger = async (t = token, q = recherche) => {
    if (!t) return;
    try {
      setEleves(await listerElevesApi(t, q));
    } catch {
      localStorage.removeItem("cm2_token");
      setToken(null);
    }
  };

  useEffect(() => {
    charger();
  }, [token]);

  const handleAuth = async (e: React.FormEvent) => {
    e.preventDefault();
    setErreur(null);
    try {
      if (modeReg) await registerApi(username, password);
      const t = await loginApi(username, password);
      localStorage.setItem("cm2_token", t);
      localStorage.setItem("cm2_user", username);
      setToken(t);
      setUser(username);
    } catch (err) {
      setErreur(err instanceof Error ? err.message : "Erreur d'authentification");
    }
  };

  if (!token) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-slate-100 p-4">
        <form onSubmit={handleAuth} className="bg-white p-6 rounded-2xl shadow-md w-full max-w-sm space-y-4">
          <h1 className="text-lg font-bold text-center text-emerald-800">
            🇸🇳 {modeReg ? "Créer un compte enseignant" : "Connexion Espace CM2"}
          </h1>
          {erreur && (
            <div className="bg-red-50 text-red-700 text-xs p-2.5 rounded-lg border border-red-200">
              {erreur}
            </div>
          )}
          <input
            required
            placeholder="Nom d'utilisateur"
            value={username}
            onChange={(e) => setUsername(e.target.value)}
            className="w-full border rounded-lg px-3 py-2 text-sm"
          />
          <input
            required
            type="password"
            placeholder="Mot de passe (min 6 car.)"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            className="w-full border rounded-lg px-3 py-2 text-sm"
          />
          <button
            type="submit"
            className="w-full bg-emerald-700 hover:bg-emerald-800 text-white py-2 rounded-lg text-sm font-semibold"
          >
            {modeReg ? "Créer le compte" : "Se connecter"}
          </button>
          <button
            type="button"
            onClick={() => setModeReg(!modeReg)}
            className="w-full text-xs text-emerald-700 hover:underline"
          >
            {modeReg ? "Déjà inscrit ? Se connecter" : "Créer un compte enseignant"}
          </button>
        </form>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-slate-50">
      <header className="bg-emerald-800 text-white px-6 py-4 flex items-center justify-between shadow">
        <div>
          <h1 className="text-lg font-bold">🇸🇳 Gestion des Notes CM2 / CFEE</h1>
          <p className="text-xs text-emerald-200">
            Connecté : {user} • {eleves.length} élève(s)
          </p>
        </div>
        <button
          onClick={() => {
            localStorage.removeItem("cm2_token");
            setToken(null);
          }}
          className="text-xs border border-emerald-400 px-3 py-1.5 rounded-lg hover:bg-emerald-700"
        >
          Déconnexion
        </button>
      </header>

      <main className="max-w-7xl mx-auto p-6 space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-3 bg-white p-4 rounded-xl shadow-sm border">
          <input
            placeholder="Rechercher un élève..."
            value={recherche}
            onChange={(e) => {
              setRecherche(e.target.value);
              charger(token, e.target.value);
            }}
            className="border rounded-lg px-3 py-1.5 text-sm w-64"
          />

          <div className="flex flex-wrap items-center gap-2">
            <input
              ref={fileRef}
              type="file"
              accept=".xlsx,.csv"
              className="hidden"
              onChange={async (e) => {
                const f = e.target.files?.[0];
                if (!f) return;
                const rep = await importerFichierApi(token, f);
                alert(
                  `Import : ${rep.nouveaux_eleves} ajouté(s), ${rep.eleves_mis_a_jour} mis à jour, ${rep.lignes_en_erreur} erreur(s).`
                );
                charger();
              }}
            />
            <button
              onClick={() => telechargerBlobApi(token, "/eleves-cm2/modele-excel", "modele_import_cm2.xlsx")}
              className="border border-emerald-300 bg-emerald-50 text-emerald-800 px-3 py-1.5 rounded-lg text-xs font-semibold"
            >
              📋 Modèle Excel
            </button>
            <button
              onClick={() => fileRef.current?.click()}
              className="border px-3 py-1.5 rounded-lg text-xs font-semibold hover:bg-slate-50"
            >
              📥 Importer Excel/CSV
            </button>
            <button
              onClick={() => telechargerBlobApi(token, "/eleves-cm2/export/proces-verbal?format=xlsx", "proces_verbal_cm2.xlsx")}
              className="bg-amber-600 text-white px-3 py-1.5 rounded-lg text-xs font-semibold hover:bg-amber-700"
            >
              🏆 PV (.xlsx)
            </button>
            <button
              onClick={() => telechargerBlobApi(token, "/eleves-cm2/export/tous-bulletins?format=pdf", "tous_les_bulletins_cm2.pdf")}
              className="border px-3 py-1.5 rounded-lg text-xs font-semibold hover:bg-slate-50"
            >
              🖨️ Tous Bulletins (.pdf)
            </button>
            <button
              onClick={() => setModalAjout(true)}
              className="bg-emerald-600 text-white px-3 py-1.5 rounded-lg text-xs font-semibold hover:bg-emerald-700"
            >
              + Nouvel élève
            </button>
          </div>
        </div>

        <div className="bg-white rounded-xl shadow-sm border overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-100 text-slate-700 uppercase border-b">
              <tr>
                <th className="p-3">Matricule</th>
                <th className="p-3">Élève</th>
                <th className="p-3">Téléphone</th>
                <th className="p-3 text-center">LC (/60)</th>
                <th className="p-3 text-center">Maths (/60)</th>
                <th className="p-3 text-center">ESVS (/48)</th>
                <th className="p-3 text-center">EPSA (/32)</th>
                <th className="p-3 text-center">Total (/200)</th>
                <th className="p-3 text-center">Moy (/10)</th>
                <th className="p-3 text-center">Décision</th>
                <th className="p-3 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y">
              {eleves.map((el) => (
                <tr key={el.id} className="hover:bg-slate-50">
                  <td className="p-3 font-mono text-slate-500">{el.matricule || "—"}</td>
                  <td className="p-3 font-semibold">
                    {el.prenom} {el.nom.toUpperCase()}
                  </td>
                  <td className="p-3">{el.phone || "—"}</td>
                  <td className="p-3 text-center">{el.total_lc}</td>
                  <td className="p-3 text-center">{el.total_maths}</td>
                  <td className="p-3 text-center">{el.total_esvs}</td>
                  <td className="p-3 text-center">{el.total_epsa}</td>
                  <td className="p-3 text-center font-bold">{el.total_general}</td>
                  <td className="p-3 text-center">{el.moyenne_sur_10.toFixed(2)}</td>
                  <td className="p-3 text-center">
                                      <span
                      className={`px-2 py-0.5 rounded-full font-semibold ${
                        el.decision === "Admis"
                          ? "bg-emerald-100 text-emerald-800"
                          : "bg-red-100 text-red-800"
                      }`}
                    >
                      {el.decision}
                    </span>
                  </td>
                  <td className="p-3 text-right space-x-2 whitespace-nowrap">
                    <button
                      onClick={() => setEdition(el)}
                      className="border border-slate-300 px-2.5 py-1 rounded hover:bg-slate-100 font-medium"
                    >
                      ✏️ Notes
                    </button>
                    <button
                      onClick={() =>
                        telechargerBlobApi(
                          token,
                          `/eleves-cm2/${el.id}/bulletin-pdf`,
                          `bulletin_${el.prenom}_${el.nom}.pdf`
                        )
                      }
                      className="bg-emerald-50 text-emerald-800 border border-emerald-200 px-2.5 py-1 rounded hover:bg-emerald-100 font-medium"
                    >
                      📄 PDF
                    </button>
                  </td>
                </tr>
              ))}
              {eleves.length === 0 && (
                <tr>
                  <td colSpan={11} className="p-8 text-center text-slate-400">
                    Aucun élève enregistré. Cliquez sur « + Nouvel élève » ou importez un fichier Excel.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </main>

      {modalAjout && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center p-4 z-50">
          <form
            onSubmit={async (e) => {
              e.preventDefault();
              await creerEleveApi(token, {
                ...nouveau,
                matricule: nouveau.matricule || null,
                phone: nouveau.phone || null,
              });
              setNouveau({ matricule: "", prenom: "", nom: "", sexe: "M", phone: "" });
              setModalAjout(false);
              charger();
            }}
            className="bg-white rounded-2xl p-6 max-w-md w-full space-y-3 shadow-xl"
          >
            <h2 className="text-base font-bold text-slate-800">Nouvel élève CM2</h2>
            <input
              placeholder="Matricule (optionnel)"
              value={nouveau.matricule}
              onChange={(e) => setNouveau({ ...nouveau, matricule: e.target.value })}
              className="w-full border rounded-lg px-3 py-1.5 text-sm"
            />
            <div className="grid grid-cols-2 gap-2">
              <input
                required
                placeholder="Prénom"
                value={nouveau.prenom}
                onChange={(e) => setNouveau({ ...nouveau, prenom: e.target.value })}
                className="border rounded-lg px-3 py-1.5 text-sm"
              />
              <input
                required
                placeholder="Nom"
                value={nouveau.nom}
                onChange={(e) => setNouveau({ ...nouveau, nom: e.target.value })}
                className="border rounded-lg px-3 py-1.5 text-sm"
              />
            </div>
            <div>
              <label className="mb-1 block text-xs font-medium text-slate-700">Sexe</label>
              <select
                value={nouveau.sexe}
                onChange={(e) => setNouveau({ ...nouveau, sexe: e.target.value as "M" | "F" })}
                className="w-full border rounded-lg px-3 py-1.5 text-sm bg-white"
              >
                <option value="M">Masculin (M)</option>
                <option value="F">Féminin (F)</option>
              </select>
            </div>
            <SenegalPhoneInput
              label="Téléphone parent"
              onChange={(v) => setNouveau({ ...nouveau, phone: v || "" })}
            />
            <div className="flex justify-end gap-2 pt-2">
              <button
                type="button"
                onClick={() => setModalAjout(false)}
                className="border px-3 py-1.5 rounded-lg text-sm hover:bg-slate-50"
              >
                Annuler
              </button>
              <button
                type="submit"
                className="bg-emerald-600 text-white px-4 py-1.5 rounded-lg text-sm font-semibold hover:bg-emerald-700"
              >
                Enregistrer
              </button>
            </div>
          </form>
        </div>
      )}

      {edition && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center p-4 z-50">
          <form
            onSubmit={async (e) => {
              e.preventDefault();
              await modifierNotesApi(token, edition.id, edition);
              setEdition(null);
              charger();
            }}
            className="bg-white rounded-2xl p-6 max-w-xl w-full space-y-4 text-xs shadow-xl max-h-[90vh] overflow-y-auto"
          >
            <h2 className="text-base font-bold text-slate-800">
              Notes de {edition.prenom} {edition.nom.toUpperCase()}
            </h2>

            <div className="grid grid-cols-3 gap-3">
              <label className="block">
                <span className="font-medium text-slate-700">LC Comp (/10)</span>
                <input
                  type="number"
                  step="0.25"
                  min={0}
                  max={10}
                  value={edition.lc_comprehension}
                  onChange={(e) => setEdition({ ...edition, lc_comprehension: +e.target.value })}
                  className="w-full border rounded-lg p-1.5 mt-1"
                />
              </label>
              <label className="block">
                <span className="font-medium text-slate-700">LC Ress (/30)</span>
                <input
                  type="number"
                  step="0.25"
                  min={0}
                  max={30}
                  value={edition.lc_ressources}
                  onChange={(e) => setEdition({ ...edition, lc_ressources: +e.target.value })}
                  className="w-full border rounded-lg p-1.5 mt-1"
                />
              </label>
              <label className="block">
                <span className="font-medium text-slate-700">LC Prod (/20)</span>
                <input
                  type="number"
                  step="0.25"
                  min={0}
                  max={20}
                  value={edition.lc_production}
                  onChange={(e) => setEdition({ ...edition, lc_production: +e.target.value })}
                  className="w-full border rounded-lg p-1.5 mt-1"
                />
              </label>

              <label className="block">
                <span className="font-medium text-slate-700">Maths Ress (/40)</span>
                <input
                  type="number"
                  step="0.25"
                  min={0}
                  max={40}
                  value={edition.maths_ressources}
                  onChange={(e) => setEdition({ ...edition, maths_ressources: +e.target.value })}
                  className="w-full border rounded-lg p-1.5 mt-1"
                />
              </label>
              <label className="block">
                <span className="font-medium text-slate-700">Maths Prob (/20)</span>
                <input
                  type="number"
                  step="0.25"
                  min={0}
                  max={20}
                  value={edition.maths_problemes}
                  onChange={(e) => setEdition({ ...edition, maths_problemes: +e.target.value })}
                  className="w-full border rounded-lg p-1.5 mt-1"
                />
              </label>
              <div />

              <label className="block">
                <span className="font-medium text-slate-700">ESVS DM (/24)</span>
                <input
                  type="number"
                  step="0.25"
                  min={0}
                  max={24}
                  value={edition.esvs_dm}
                  onChange={(e) => setEdition({ ...edition, esvs_dm: +e.target.value })}
                  className="w-full border rounded-lg p-1.5 mt-1"
                />
              </label>
              <label className="block">
                <span className="font-medium text-slate-700">ESVS EDD (/24)</span>
                <input
                  type="number"
                  step="0.25"
                  min={0}
                  max={24}
                  value={edition.esvs_edd}
                  onChange={(e) => setEdition({ ...edition, esvs_edd: +e.target.value })}
                  className="w-full border rounded-lg p-1.5 mt-1"
                />
              </label>
              <div />

              <label className="block">
                <span className="font-medium text-slate-700">EPSA Dessin (/10)</span>
                <input
                  type="number"
                  step="0.25"
                  min={0}
                  max={10}
                  value={edition.epsa_dessin}
                  onChange={(e) => setEdition({ ...edition, epsa_dessin: +e.target.value })}
                  className="w-full border rounded-lg p-1.5 mt-1"
                />
              </label>
              <label className="block">
                <span className="font-medium text-slate-700">EPSA Récit (/10)</span>
                <input
                  type="number"
                  step="0.25"
                  min={0}
                  max={10}
                  value={edition.epsa_recitation}
                  onChange={(e) => setEdition({ ...edition, epsa_recitation: +e.target.value })}
                  className="w-full border rounded-lg p-1.5 mt-1"
                />
              </label>
              <label className="block">
                <span className="font-medium text-slate-700">EPSA EPS (/12)</span>
                <input
                  type="number"
                  step="0.25"
                  min={0}
                  max={12}
                  value={edition.epsa_eps}
                  onChange={(e) => setEdition({ ...edition, epsa_eps: +e.target.value })}
                  className="w-full border rounded-lg p-1.5 mt-1"
                />
              </label>
            </div>

            <label className="block">
              <span className="font-medium text-slate-700">Observation</span>
              <input
                type="text"
                placeholder="Appréciation de l'enseignant..."
                value={edition.observation || ""}
                onChange={(e) => setEdition({ ...edition, observation: e.target.value })}
                className="w-full border rounded-lg p-1.5 mt-1"
              />
            </label>

            <div className="flex justify-end gap-2 pt-2">
              <button
                type="button"
                onClick={() => setEdition(null)}
                className="border px-3 py-1.5 rounded-lg text-sm hover:bg-slate-50"
              >
                Annuler
              </button>
              <button
                type="submit"
                className="bg-emerald-600 text-white px-4 py-1.5 rounded-lg text-sm font-semibold hover:bg-emerald-700"
              >
                Sauvegarder
              </button>
            </div>
          </form>
        </div>
      )}
    </div>
  );
}
