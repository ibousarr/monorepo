import io
import zipfile
from datetime import datetime
import pandas as pd
from fastapi import Depends, FastAPI, File, HTTPException, Query, UploadFile, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from fastapi.security import OAuth2PasswordRequestForm
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation
from pydantic import ValidationError
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
from sqlalchemy.orm import Session
from auth import creer_access_token, get_current_user, hacher_mot_de_passe, verifier_mot_de_passe
from database import Base, engine, get_db
from models import Eleve_cm2, User
from schemas import EleveCM2Create, EleveCM2Out, EleveCM2Update, Token, UserCreate, UserOut

Base.metadata.create_all(bind=engine)
app = FastAPI(title="API Gestion Scolaire CM2 & Téléphone Sénégal", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# --- AUTHENTIFICATION ---

@app.post("/auth/register", response_model=UserOut, status_code=status.HTTP_201_CREATED, tags=["Auth"])
def inscrire_utilisateur(user_in: UserCreate, db: Session = Depends(get_db)):
    if db.query(User).filter(User.username == user_in.username).first():
        raise HTTPException(status_code=400, detail="Ce nom d'utilisateur est déjà utilisé.")
    user = User(
        username=user_in.username,
        email=user_in.email,
        hashed_password=hacher_mot_de_passe(user_in.password),
        role=user_in.role,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@app.post("/auth/login", response_model=Token, tags=["Auth"])
def connecter_utilisateur(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == form_data.username).first()
    if not user or not verifier_mot_de_passe(form_data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Nom d'utilisateur ou mot de passe incorrect.")
    return {"access_token": creer_access_token({"sub": user.username, "role": user.role}), "token_type": "bearer"}


# --- CRUD ÉLÈVES CM2 ---

@app.post("/eleves-cm2", response_model=EleveCM2Out, status_code=status.HTTP_201_CREATED, tags=["Élèves CM2"])
def creer_eleve_cm2(eleve_in: EleveCM2Create, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    if eleve_in.matricule and db.query(Eleve_cm2).filter(Eleve_cm2.matricule == eleve_in.matricule).first():
        raise HTTPException(status_code=400, detail=f"Le matricule '{eleve_in.matricule}' existe déjà.")
    eleve = Eleve_cm2(**eleve_in.model_dump())
    db.add(eleve)
    db.commit()
    db.refresh(eleve)
    return eleve


@app.get("/eleves-cm2", response_model=list[EleveCM2Out], tags=["Élèves CM2"])
def lister_eleves_cm2(recherche: str | None = Query(None), db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    query = db.query(Eleve_cm2)
    if recherche:
        m = f"%{recherche}%"
        query = query.filter(
            (Eleve_cm2.nom.ilike(m)) | (Eleve_cm2.prenom.ilike(m)) | (Eleve_cm2.matricule.ilike(m))
        )
    return query.order_by(Eleve_cm2.nom.asc(), Eleve_cm2.prenom.asc()).all()


@app.patch("/eleves-cm2/{eleve_id}", response_model=EleveCM2Out, tags=["Élèves CM2"])
def modifier_eleve_cm2(eleve_id: int, maj: EleveCM2Update, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    eleve = db.query(Eleve_cm2).filter(Eleve_cm2.id == eleve_id).first()
    if not eleve:
        raise HTTPException(status_code=404, detail="Élève introuvable.")
    for k, v in maj.model_dump(exclude_unset=True).items():
        setattr(eleve, k, v)
    db.commit()
    db.refresh(eleve)
    return eleve


@app.delete("/eleves-cm2/{eleve_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Élèves CM2"])
def supprimer_eleve_cm2(eleve_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    eleve = db.query(Eleve_cm2).filter(Eleve_cm2.id == eleve_id).first()
    if not eleve:
        raise HTTPException(status_code=404, detail="Élève introuvable.")
    db.delete(eleve)
    db.commit()


# --- MODÈLE EXCEL & IMPORT ---

@app.get("/eleves-cm2/modele-excel", tags=["Import / Export"])
def telecharger_modele_excel(_: User = Depends(get_current_user)):
    colonnes = [
        "matricule", "prenom", "nom", "sexe", "datnais", "lieunais", "email", "phone", "adresse",
        "lc_comprehension", "lc_ressources", "lc_production",
        "maths_ressources", "maths_problemes", "esvs_dm", "esvs_edd",
        "epsa_dessin", "epsa_recitation", "epsa_eps", "observation",
    ]
    exemple = [{
        "matricule": "CM2-2026-001", "prenom": "Fatou", "nom": "Ndiaye", "sexe": "F",
        "datnais": "2015-04-12", "lieunais": "Dakar", "email": "parent@exemple.sn",
        "phone": "+221 77 554 41 91", "adresse": "Liberté 6, Dakar",
        "lc_comprehension": 8.5, "lc_ressources": 24.0, "lc_production": 16.0,
        "maths_ressources": 32.0, "maths_problemes": 15.0, "esvs_dm": 19.0, "esvs_edd": 20.0,
        "epsa_dessin": 8.0, "epsa_recitation": 9.0, "epsa_eps": 10.5, "observation": "Très bonne élève",
    }]
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        pd.DataFrame(exemple, columns=colonnes).to_excel(writer, index=False, sheet_name="Eleves_CM2")
        ws = writer.sheets["Eleves_CM2"]
        fill = PatternFill(start_color="065F46", end_color="065F46", fill_type="solid")
        font = Font(color="FFFFFF", bold=True)
        for idx, col in enumerate(colonnes, start=1):
            c = ws.cell(row=1, column=idx)
            c.fill, c.font = fill, font
            ws.column_dimensions[get_column_letter(idx)].width = max(len(col) + 4, 15)
        dv_sexe = DataValidation(type="list", formula1='"M,F"', allow_blank=True)
        ws.add_data_validation(dv_sexe)
        dv_sexe.add("D2:D500")
    buffer.seek(0)
    return StreamingResponse(
        buffer,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": "attachment; filename=modele_import_cm2.xlsx"},
    )


@app.post("/eleves-cm2/import", tags=["Import / Export"])
async def importer_eleves_cm2(fichier: UploadFile = File(...), db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    nom = (fichier.filename or "").lower()
    if not nom.endswith((".xlsx", ".xls", ".csv")):
        raise HTTPException(status_code=400, detail="Format non supporté (.xlsx ou .csv requis).")
    contenu = await fichier.read()
    df = pd.read_csv(io.BytesIO(contenu), sep=None, engine="python") if nom.endswith(".csv") else pd.read_excel(io.BytesIO(contenu))
    df.columns = [str(c).strip().lower() for c in df.columns]
    if not {"prenom", "nom"}.issubset(set(df.columns)):
        raise HTTPException(status_code=400, detail="Colonnes 'prenom' et 'nom' obligatoires.")
    df = df.where(pd.notnull(df), None)
    importes, maj, erreurs = 0, 0, []
    for idx, row in df.iterrows():
        data = row.to_dict()
        if data.get("phone") is not None:
            data["phone"] = str(data["phone"]).replace(".0", "").strip() or None
        for k in [
            "lc_comprehension", "lc_ressources", "lc_production",
            "maths_ressources", "maths_problemes", "esvs_dm", "esvs_edd",
            "epsa_dessin", "epsa_recitation", "epsa_eps",
        ]:
            if data.get(k) is None:
                data.pop(k, None)
        if data.get("observation") is None:
            data["observation"] = ""
        try:
            valide = EleveCM2Create(**data)
        except ValidationError as ve:
            erreurs.append({"ligne": idx + 2, "erreurs": [f"{e['loc'][0]}: {e['msg']}" for e in ve.errors()]})
            continue
        existant = db.query(Eleve_cm2).filter(Eleve_cm2.matricule == valide.matricule).first() if valide.matricule else None
        if existant:
            for k, v in valide.model_dump().items():
                setattr(existant, k, v)
            maj += 1
        else:
            db.add(Eleve_cm2(**valide.model_dump()))
            importes += 1
    db.commit()
    return {
        "statut": "Import terminé",
        "nouveaux_eleves": importes,
        "eleves_mis_a_jour": maj,
        "lignes_en_erreur": len(erreurs),
        "details_erreurs": erreurs,
    }


# --- EXPORT PV & BULLETINS PDF ---
@app.get("/eleves-cm2/export/proces-verbal", tags=["Import / Export"])
def exporter_pv(format: str = Query("xlsx", pattern="^(xlsx|csv)$"), db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    eleves = db.query(Eleve_cm2).all()
    if not eleves:
        raise HTTPException(status_code=404, detail="Aucun élève enregistré.")
    tries = sorted(eleves, key=lambda e: (e.total_general, e.total_lc, e.total_maths), reverse=True)
    lignes, rang, dernier = [], 0, None
    for idx, el in enumerate(tries, start=1):
        if el.total_general != dernier:
            rang, dernier = idx, el.total_general
        lignes.append({
            "Rang": f"{rang}er" if rang == 1 else f"{rang}e",
            "Matricule": el.matricule or "",
            "Prénom": el.prenom,
            "Nom": el.nom.upper(),
            "Sexe": el.sexe,
            "Téléphone": el.phone or "",
            "LC (/60)": el.total_lc,
            "Maths (/60)": el.total_maths,
            "ESVS (/48)": el.total_esvs,
            "EPSA (/32)": el.total_epsa,
            "Total (/200)": el.total_general,
            "Moyenne (/10)": el.moyenne_sur_10,
            "Décision": "ADMIS" if el.total_general >= 100 else "AJOURNÉ",
        })
    df = pd.DataFrame(lignes)
    buf = io.BytesIO()
    if format == "csv":
        df.to_csv(buf, index=False, sep=";", encoding="utf-8-sig")
        buf.seek(0)
        return StreamingResponse(
            buf,
            media_type="text/csv",
            headers={"Content-Disposition": "attachment; filename=proces_verbal_cm2.csv"},
        )
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="PV_CM2")
    buf.seek(0)
    return StreamingResponse(
        buf,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": "attachment; filename=proces_verbal_cm2.xlsx"},
    )


def construire_elements_bulletin(eleve: Eleve_cm2, rang: int, effectif: int) -> list:
    styles = getSampleStyleSheet()
    s_titre = ParagraphStyle("T", parent=styles["Heading1"], fontSize=14, alignment=1, textColor=colors.HexColor("#065f46"))
    s_sub = ParagraphStyle("S", parent=styles["Normal"], fontSize=9, alignment=1, textColor=colors.HexColor("#475569"), spaceAfter=10)
    elements = [
        Paragraph("RÉPUBLIQUE DU SÉNÉGAL", s_sub),
        Paragraph("BULLETIN D'ÉVALUATION — CLASSE DE CM2 (ESSAI CFEE)", s_titre),
        Paragraph(f"Édité le {datetime.now().strftime('%d/%m/%Y')}", s_sub),
    ]
    infos = Table(
        [
            ["Élève :", f"{eleve.prenom} {eleve.nom.upper()}", "Matricule :", eleve.matricule or "—"],
            ["Téléphone :", eleve.phone or "—", "Classement :", f"{rang}{'er' if rang == 1 else 'e'} / {effectif}"],
        ],
        colWidths=[3.5 * cm, 6.5 * cm, 3.5 * cm, 4.5 * cm],
    )
    infos.setStyle(TableStyle([
        ("BOX", (0, 0), (-1, -1), 0.8, colors.grey),
        ("INNERGRID", (0, 0), (-1, -1), 0.4, colors.lightgrey),
        ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
        ("FONTNAME", (2, 0), (2, -1), "Helvetica-Bold"),
        ("PADDING", (0, 0), (-1, -1), 5),
    ]))
    elements.extend([infos, Spacer(1, 0.4 * cm)])
    notes = Table(
        [
            ["DOMAINES & ÉPREUVES", "NOTE", "BARÈME", "TOTAL"],
            ["1. Langue et Communication", "", "", f"{eleve.total_lc} / 60"],
            ["   • Compréhension / Ressources / Production", f"{eleve.lc_comprehension} | {eleve.lc_ressources} | {eleve.lc_production}", "10 / 30 / 20", ""],
            ["2. Mathématiques", "", "", f"{eleve.total_maths} / 60"],
            ["   • Ressources / Résolution de problèmes", f"{eleve.maths_ressources} | {eleve.maths_problemes}", "40 / 20", ""],
            ["3. ESVS (Découverte du Monde & EDD)", f"{eleve.esvs_dm} | {eleve.esvs_edd}", "24 / 24", f"{eleve.total_esvs} / 48"],
            ["4. EPSA (Dessin / Récitation / EPS)", f"{eleve.epsa_dessin} | {eleve.epsa_recitation} | {eleve.epsa_eps}", "10 / 10 / 12", f"{eleve.total_epsa} / 32"],
            ["TOTAL GÉNÉRAL", f"{eleve.total_general}", "/ 200", f"Moy : {eleve.moyenne_sur_10:.2f}/10"],
        ],
        colWidths=[8.5 * cm, 4.0 * cm, 2.5 * cm, 3.0 * cm],
    )
    notes.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#065f46")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("ALIGN", (1, 0), (-1, -1), "CENTER"),
        ("BOX", (0, 0), (-1, -1), 1, colors.HexColor("#065f46")),
        ("INNERGRID", (0, 0), (-1, -1), 0.4, colors.grey),
        ("BACKGROUND", (0, -1), (-1, -1), colors.HexColor("#ecfdf5")),
        ("FONTNAME", (0, -1), (-1, -1), "Helvetica-Bold"),
        ("PADDING", (0, 0), (-1, -1), 6),
    ]))
    admis = eleve.total_general >= 100.0
    elements.extend([
        notes,
        Spacer(1, 0.4 * cm),
        Paragraph(f"DÉCISION : {'ADMIS(E) EN SIXIÈME' if admis else 'AJOURNÉ(E)'} — Observation : {eleve.observation or 'RAS'}", styles["Normal"]),
    ])
    return elements


@app.get("/eleves-cm2/{eleve_id}/bulletin-pdf", tags=["Import / Export"])
def bulletin_individuel_pdf(eleve_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    eleves = db.query(Eleve_cm2).all()
    cible = next((e for e in eleves if e.id == eleve_id), None)
    if not cible:
        raise HTTPException(status_code=404, detail="Élève introuvable.")
    tries = sorted(eleves, key=lambda e: e.total_general, reverse=True)
    rang = next(i for i, e in enumerate(tries, 1) if e.total_general == cible.total_general)
    buf = io.BytesIO()
    SimpleDocTemplate(buf, pagesize=A4).build(construire_elements_bulletin(cible, rang, len(eleves)))
    buf.seek(0)
    return StreamingResponse(
        buf,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=bulletin_{cible.prenom}_{cible.nom}.pdf"},
    )


@app.get("/eleves-cm2/export/tous-bulletins", tags=["Import / Export"])
def exporter_tous_bulletins(format: str = Query("pdf", pattern="^(pdf|zip)$"), db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    eleves = db.query(Eleve_cm2).all()
    if not eleves:
        raise HTTPException(status_code=404, detail="Aucun élève enregistré.")
    tries = sorted(eleves, key=lambda e: (e.total_general, e.total_lc, e.total_maths), reverse=True)
    classes, rang, dernier = [], 0, None
    for idx, el in enumerate(tries, 1):
        if el.total_general != dernier:
            rang, dernier = idx, el.total_general
        classes.append((rang, el))
    if format == "pdf":
        buf, elements = io.BytesIO(), []
        for idx, (r, el) in enumerate(classes):
            elements.extend(construire_elements_bulletin(el, r, len(classes)))
            if idx < len(classes) - 1:
                elements.append(PageBreak())
        SimpleDocTemplate(buf, pagesize=A4).build(elements)
        buf.seek(0)
        return StreamingResponse(
            buf,
            media_type="application/pdf",
            headers={"Content-Disposition": "attachment; filename=tous_les_bulletins_cm2.pdf"},
        )
    zip_buf = io.BytesIO()
    with zipfile.ZipFile(zip_buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for r, el in classes:
            b = io.BytesIO()
            SimpleDocTemplate(b, pagesize=A4).build(construire_elements_bulletin(el, r, len(classes)))
            zf.writestr(f"{r:02d}_bulletin_{el.prenom}_{el.nom}.pdf".replace(" ", ""), b.getvalue())
    zip_buf.seek(0)
    return StreamingResponse(
        zip_buf,
        media_type="application/zip",
        headers={"Content-Disposition": "attachment; filename=bulletins_classe_cm2.zip"},
    )
