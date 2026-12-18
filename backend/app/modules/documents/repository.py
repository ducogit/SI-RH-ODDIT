
from sqlalchemy.orm import Session

from app.modules.documents.models import Document


# 1. Créer un document
def create(db: Session, document_data: dict):
    document = Document(**document_data)

    db.add(document)
    db.commit()
    db.refresh(document)

    return document


# 2. Récupérer un document par son ID
def get_by_id(db: Session, document_id: int):
    return db.query(Document).filter(
        Document.id == document_id
    ).first()


# 3. Récupérer les documents d'un employé
# avec recherche et pagination
def get_by_employe(
    db: Session,
    employe_id: int,
    skip: int = 0,
    limit: int = 10,
    recherche: str | None = None,
    categorie: str | None = None
):
    query = db.query(Document).filter(
        Document.employe_id == employe_id
    )

    # Recherche par nom de fichier
    if recherche:
        query = query.filter(
            Document.nom_fichier.ilike(f"%{recherche}%")
        )

    # Filtrage par catégorie
    if categorie:
        query = query.filter(
            Document.categorie.ilike(f"%{categorie}%")
        )

    return query.order_by(
        Document.date_creation.desc()
    ).offset(skip).limit(limit).all()


# 4. Supprimer un document
def delete(db: Session, document: Document):
    db.delete(document)
    db.commit()
