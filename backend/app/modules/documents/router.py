
from fastapi import (
    APIRouter,
    Depends,
    UploadFile,
    File,
    Form,
    Query
)
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.config.database import get_db
from app.modules.documents import service
from app.modules.documents.schemas import DocumentResponse
from app.core.dependencies import (
    get_utilisateur_connecte,
    verifier_role
)


router = APIRouter(
    prefix="/documents",
    tags=["Documents"]
)


# 1. Ajouter un document
@router.post(
    "/upload",
    response_model=DocumentResponse
)
def upload_document(
    employe_id: int = Form(...),
    categorie: str = Form(...),
    fichier: UploadFile = File(...),
    db: Session = Depends(get_db),
    utilisateur=Depends(
        verifier_role(["administrateur", "RH"])
    )
):
    return service.upload_document(
        db,
        employe_id,
        categorie,
        fichier
    )


# 2. Consulter les documents avec recherche et pagination
@router.get(
    "/employe/{employe_id}",
    response_model=list[DocumentResponse]
)
def get_documents_employe(
    employe_id: int,
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    recherche: str | None = Query(None),
    categorie: str | None = Query(None),
    db: Session = Depends(get_db),
    utilisateur=Depends(get_utilisateur_connecte)
):
    return service.get_documents_employe(
        db=db,
        employe_id=employe_id,
        page=page,
        limit=limit,
        recherche=recherche,
        categorie=categorie
    )


# 3. Télécharger un document
@router.get("/{document_id}/download")
def download_document(
    document_id: int,
    db: Session = Depends(get_db),
    utilisateur=Depends(get_utilisateur_connecte)
):
    document = service.download_document(
        db,
        document_id
    )

    return FileResponse(
        path=document.chemin_fichier,
        filename=document.nom_fichier,
        media_type=document.type_mime
    )


# 4. Supprimer un document
@router.delete("/{document_id}")
def delete_document(
    document_id: int,
    db: Session = Depends(get_db),
    utilisateur=Depends(
        verifier_role(["administrateur", "RH"])
    )
):
    return service.delete_document(
        db,
        document_id
    )
