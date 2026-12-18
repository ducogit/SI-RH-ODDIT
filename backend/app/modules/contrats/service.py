
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from fastapi import HTTPException

from app.modules.contrats import repository
from app.modules.employes import repository as employe_repository


# 1. Récupérer tous les contrats
def get_contrats(db: Session):

    return repository.get_all(db)


# 2. Récupérer un contrat par son ID
def get_contrat(db: Session, contrat_id: int):

    contrat = repository.get_by_id(db, contrat_id)

    if contrat is None:
        raise HTTPException(
            status_code=404,
            detail="Contrat introuvable"
        )

    return contrat


# 3. Récupérer les contrats d'un employé
def get_contrats_employe(db: Session, employe_id: int):

    # Vérifier si l'employé existe
    employe = employe_repository.get_by_id(
        db,
        employe_id
    )

    if employe is None:
        raise HTTPException(
            status_code=404,
            detail="Employé introuvable"
        )

    return repository.get_by_employe(db, employe_id)


# 4. Créer un contrat
def creer_contrat(db: Session, donnees):

    # Vérifier si l'employé existe
    employe = employe_repository.get_by_id(
        db,
        donnees.employe_id
    )

    if employe is None:
        raise HTTPException(
            status_code=404,
            detail="Employé introuvable"
        )

    try:
        nouveau_contrat = repository.create(db, donnees)

        db.commit()
        db.refresh(nouveau_contrat)

        return nouveau_contrat

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Impossible de créer ce contrat"
        )

    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Erreur lors de l'enregistrement du contrat"
        )


# 5. Modifier un contrat
def modifier_contrat(
    db: Session,
    contrat_id: int,
    donnees
):

    # Vérifier si le contrat existe
    contrat = get_contrat(db, contrat_id)

    # Récupérer uniquement les champs envoyés
    modifications = donnees.model_dump(exclude_unset=True)

    try:
        repository.update(db, contrat, modifications)

        db.commit()
        db.refresh(contrat)

        return contrat

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Impossible de modifier ce contrat"
        )

    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Erreur lors de la modification du contrat"
        )


# 6. Supprimer un contrat
def supprimer_contrat(db: Session, contrat_id: int):

    # Vérifier si le contrat existe
    contrat = get_contrat(db, contrat_id)

    try:
        repository.delete(db, contrat)

        db.commit()

        return {
            "message": "Contrat supprimé avec succès"
        }

    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Erreur lors de la suppression du contrat"
        )
