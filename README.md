# 🇸🇳 Portail Évaluation CM2 & Validation Téléphone Sénégal (+221)

Système complet de gestion des candidats au CFEE / Entrée en Sixième (/200 points) avec validation des numéros sénégalais (`+221`), authentification JWT, import/export Excel et génération de bulletins PDF.

## Démarrage rapide (Production)
```bash
docker compose up -d --build
```
- **Application Web** : `http://localhost`
- **Documentation API (Swagger)** : `http://localhost/api/docs`

## Lancer les tests unitaires
- **Backend** : `cd backend && pytest -v`
- **Frontend** : `cd frontend && npm test`
