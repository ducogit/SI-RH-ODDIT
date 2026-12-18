import uuid

from fastapi import Request, Response

from app.config.settings import settings
from app.modules.appareils import repository


COOKIE_NAME = "oddit_device_id"


def analyser_navigateur(user_agent: str):
    ua = user_agent.lower()

    if "edg/" in ua:
        navigateur = "Microsoft Edge"
    elif "chrome/" in ua:
        navigateur = "Google Chrome"
    elif "firefox/" in ua:
        navigateur = "Mozilla Firefox"
    elif "safari/" in ua:
        navigateur = "Safari"
    else:
        navigateur = "Inconnu"

    if "android" in ua:
        systeme = "Android"
    elif "iphone" in ua or "ipad" in ua:
        systeme = "iOS"
    elif "windows" in ua:
        systeme = "Windows"
    elif "mac os" in ua or "macintosh" in ua:
        systeme = "macOS"
    elif "linux" in ua:
        systeme = "Linux"
    else:
        systeme = "Inconnu"

    if "ipad" in ua or "tablet" in ua:
        type_appareil = "Tablette"
    elif any(x in ua for x in ["mobile", "android", "iphone"]):
        type_appareil = "Mobile"
    else:
        type_appareil = "Ordinateur"

    return navigateur, systeme, type_appareil


def obtenir_ip(request: Request):
    return request.client.host if request.client else None


def obtenir_appareil(db, request: Request, response: Response):
    identifiant = request.cookies.get(COOKIE_NAME)

    if not identifiant:
        identifiant = str(uuid.uuid4())

        response.set_cookie(
            key=COOKIE_NAME,
            value=identifiant,
            httponly=True,
            secure=not settings.DEBUG,
            samesite="lax",
            path="/",
            max_age=60 * 60 * 24 * 365
        )

    user_agent = request.headers.get("user-agent", "")
    navigateur, systeme, type_appareil = analyser_navigateur(user_agent)
    adresse_ip = obtenir_ip(request)

    appareil = repository.get_by_identifiant(db, identifiant)

    if appareil:
        return repository.update(
            db,
            appareil,
            {
                "navigateur": navigateur,
                "systeme": systeme,
                "type_appareil": type_appareil,
                "derniere_ip": adresse_ip
            }
        )

    return repository.create(
        db,
        {
            "identifiant": identifiant,
            "nom_appareil": f"{type_appareil} - {systeme}",
            "type_appareil": type_appareil,
            "systeme": systeme,
            "navigateur": navigateur,
            "derniere_ip": adresse_ip
        }
    )


def revoquer_appareil(db, appareil_id: int):
    appareil = repository.get_by_id(db, appareil_id)

    if not appareil:
        return None

    appareil.actif = False
    db.commit()
    db.refresh(appareil)

    return appareil