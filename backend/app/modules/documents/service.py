
import os
import uuid
from pathlib import Path

from fastapi import HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.config.settings import settings
from app.modules.documents import repository
from app.modules.employes.repository import get_by_id


# Configuration du stockage
UPLOAD_DIR = Path(settings.UPLOAD_DIR)

TAILLE_MAX = 10 * 1024 * 1024  # 10 Mo

EXTENSIONS_AUTORISEES = {
    ".pdf",
    ".jpg",
    ".jpeg",
    ".png"
}


# 1. Ajouter un document
def upload_document(
    db: Session,
    employe_id: int,
    categorie: str,
    fichier: UploadFile
):
    employe = get_by_id(db, employe_id)

    if not employe:
        raise HTTPException(
            status_code=404,
            detail="Employé introuvable"
        )

    if not fichier.filename:
        raise HTTPException(
            status_code=400,
            detail="Nom de fichier invalide"
        )

    extension = Path(fichier.filename).suffix.lower()

    if extension not in EXTENSIONS_AUTORISEES:
        raise HTTPException(
            status_code=400,
            detail="Format de fichier non autorisé"
        )

    contenu = fichier.file.read(TAILLE_MAX + 1)

    if not contenu:
        raise HTTPException(
            status_code=400,
            detail="Le fichier est vide"
        )

    if len(contenu) > TAILLE_MAX:
        raise HTTPException(
            status_code=400,
            detail="Le fichier dépasse la limite de 10 Mo"
        )

    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

    nom_stockage = f"{uuid.uuid4().hex}{extension}"
    chemin = UPLOAD_DIR / nom_stockage

    with open(chemin, "wb") as fichier_stockage:
        fichier_stockage.write(contenu)

    document_data = {
        "nom_fichier": Path(fichier.filename).name,
        "chemin_fichier": str(chemin),
        "type_mime": fichier.content_type or "application/octet-stream",
        "taille": len(contenu),
        "categorie": categorie,
        "employe_id": employe_id
    }

    try:
        return repository.create(db, document_data)

    except Exception:
        if chemin.exists():
            chemin.unlink()
        raise


# 2. Consulter les documents avec recherche et pagination
def get_documents_employe(
    db: Session,
    employe_id: int,
    page: int = 1,
    limit: int = 10,
    recherche: str | None = None,
    categorie: str | None = None
):
    employe = get_by_id(db, employe_id)

    if not employe:
        raise HTTPException(
            status_code=404,
            detail="Employé introuvable"
        )

    if page < 1:
        raise HTTPException(
            status_code=400,
            detail="Le numéro de page doit être supérieur ou égal à 1"
        )

    if limit < 1 or limit > 100:
        raise HTTPException(
            status_code=400,
            detail="La limite doit être comprise entre 1 et 100"
        )

    skip = (page - 1) * limit

    return repository.get_by_employe(
        db=db,
        employe_id=employe_id,
        skip=skip,
        limit=limit,
        recherche=recherche,
        categorie=categorie
    )


# 3. Télécharger un document
def download_document(
    db: Session,
    document_id: int
):
    document = repository.get_by_id(db, document_id)

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document introuvable"
        )

    chemin = Path(document.chemin_fichier)

    if not chemin.is_file():
        raise HTTPException(
            status_code=404,
            detail="Fichier physique introuvable"
        )

    return document


# 4. Supprimer un document
def delete_document(
    db: Session,
    document_id: int
):
    document = repository.get_by_id(db, document_id)

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document introuvable"
        )

    chemin = Path(document.chemin_fichier)

    repository.delete(db, document)

    if chemin.is_file():
        os.remove(chemin)

    return {
        "message": "Document supprimé avec succès"
    }
