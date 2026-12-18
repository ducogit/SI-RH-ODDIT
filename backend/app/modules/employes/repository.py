from sqlalchemy.orm import Session

from app.modules.employes.models import Employe


# READ : tous les employés
def get_all(db: Session):
    return db.query(Employe).all()


# READ : employé par ID
def get_by_id(db: Session, employe_id: int):
    return db.query(Employe).filter(
        Employe.id == employe_id
    ).first()


# READ : employé par matricule
def get_by_matricule(db: Session, matricule: str):
    return db.query(Employe).filter(
        Employe.matricule == matricule
    ).first()


# CREATE : créer un employé
def create(db: Session, donnees):

    nouvel_employe = Employe(
        matricule=donnees.matricule,
        nom=donnees.nom,
        prenom=donnees.prenom,
        salaire=donnees.salaire,
        telephone=donnees.telephone
    )

    db.add(nouvel_employe)
    db.flush()

    return nouvel_employe


# UPDATE : modifier un employé
def update(db: Session, employe, donnees):

    for champ, valeur in donnees.items():
        setattr(employe, champ, valeur)

    db.flush()

    return employe


# DELETE : supprimer un employé
def delete(db: Session, employe):

    db.delete(employe)
    db.flush()