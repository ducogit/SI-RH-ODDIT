
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from fastapi import HTTPException

from app.modules.employes import repository


# 1. Récupérer tous les employés
def get_employes(db: Session):

    return repository.get_all(db)


# 2. Récupérer un employé par son ID
def get_employe(db: Session, employe_id: int):

    employe = repository.get_by_id(db, employe_id)

    if employe is None:
        raise HTTPException(
            status_code=404,
            detail="Employé introuvable"
        )

    return employe


# 3. Créer un employé
def creer_employe(db: Session, donnees):

    # Vérifier si le matricule existe déjà
    employe_existant = repository.get_by_matricule(
        db,
        donnees.matricule
    )

    if employe_existant:
        raise HTTPException(
            status_code=409,
            detail="Ce matricule existe déjà"
        )

    try:
        nouvel_employe = repository.create(db, donnees)

        db.commit()
        db.refresh(nouvel_employe)

        return nouvel_employe

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Ce matricule existe déjà"
        )

    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Erreur lors de l'enregistrement de l'employé"
        )


# 4. Modifier un employé
def modifier_employe(
    db: Session,
    employe_id: int,
    donnees
):

    # Vérifier si l'employé existe
    employe = get_employe(db, employe_id)

    # Récupérer uniquement les champs envoyés
    modifications = donnees.model_dump(exclude_unset=True)

    try:
        repository.update(db, employe, modifications)

        db.commit()
        db.refresh(employe)

        return employe

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Impossible de modifier cet employé : donnée déjà utilisée"
        )

    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Erreur lors de la modification"
        )


# 5. Supprimer un employé
def supprimer_employe(db: Session, employe_id: int):

    # Vérifier si l'employé existe
    employe = get_employe(db, employe_id)

    # Vérifier s'il possède des contrats
    if employe.contrats:
        raise HTTPException(
            status_code=409,
            detail="Impossible de supprimer un employé qui possède des contrats"
        )

    try:
        repository.delete(db, employe)

        db.commit()

        return {
            "message": "Employé supprimé avec succès"
        }

    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Erreur lors de la suppression"
        )
