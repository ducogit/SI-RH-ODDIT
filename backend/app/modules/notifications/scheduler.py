
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger

from app.config.database import get_db
from app.modules.notifications.service import verifier_expiration_contrats


scheduler = BackgroundScheduler(timezone="Indian/Antananarivo")


def executer_verification_contrats():
    generateur = get_db()
    db = next(generateur)

    try:
        nombre = verifier_expiration_contrats(db)
        print(
            f"Vérification des contrats terminée. "
            f"Notifications traitées : {nombre}"
        )
    except Exception as erreur:
        db.rollback()
        print(f"Erreur du contrôle des contrats : {erreur}")
    finally:
        generateur.close()


def demarrer_scheduler():
    if not scheduler.running:
        scheduler.add_job(
            executer_verification_contrats,
            trigger=CronTrigger(
                hour=7,
                minute=0,
                timezone="Indian/Antananarivo"
            ),
            id="verification_expiration_contrats",
            replace_existing=True,
            max_instances=1,
            coalesce=True
        )

        scheduler.start()


def arreter_scheduler():
    if scheduler.running:
        scheduler.shutdown()
