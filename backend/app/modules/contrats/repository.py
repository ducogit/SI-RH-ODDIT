from sqlalchemy.orm import Session

from app.modules.contrats.models import Contrat


# READ : tous les contrats
def get_all(db: Session):
    return db.query(Contrat).all()


# READ : contrat par ID
def get_by_id(db: Session, contrat_id: int):
    return db.query(Contrat).filter(
        Contrat.id == contrat_id
    ).first()


# READ : contrats d'un employé
def get_by_employe(db: Session, employe_id: int):
    return db.query(Contrat).filter(
        Contrat.employe_id == employe_id
    ).all()


# CREATE : créer un contrat
def create(db: Session, donnees):

    nouveau_contrat = Contrat(
        type_contrat=donnees.type_contrat,
        salaire=donnees.salaire,
        date_debut=donnees.date_debut,
        date_fin=donnees.date_fin,
        employe_id=donnees.employe_id
    )

    db.add(nouveau_contrat)
    db.flush()

    return nouveau_contrat


# UPDATE : modifier un contrat
def update(db: Session, contrat, donnees):

    for champ, valeur in donnees.items():
        setattr(contrat, champ, valeur)

    db.flush()

    return contrat


# DELETE : supprimer un contrat
def delete(db: Session, contrat):

    db.delete(contrat)
    db.flush()