"""Document upload/download router."""
import uuid
from pathlib import Path

import aiofiles
from fastapi import APIRouter, Depends, HTTPException, UploadFile, status
from fastapi.responses import FileResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.auth import current_active_user
from src.core.database import get_db
from src.dependencies.auth import require_admin, require_any_role
from src.models.inventory import Document
from src.models.user import User

router = APIRouter(prefix="/assets/{asset_id}/documents", tags=["documents"])

UPLOAD_DIR = Path("uploads/documents")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50 MB


@router.get("", dependencies=[Depends(require_any_role)])
async def list_documents(asset_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Document).where(Document.asset_id == asset_id))
    return result.scalars().all()


@router.post("", status_code=status.HTTP_201_CREATED, dependencies=[Depends(require_admin)])
async def upload_document(
    asset_id: uuid.UUID,
    file: UploadFile,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(current_active_user),
):
    content = await file.read()
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail="File exceeds the 50 MB limit.",
        )
    doc_id = uuid.uuid4()
    file_path = UPLOAD_DIR / f"{doc_id}_{file.filename}"
    async with aiofiles.open(file_path, "wb") as f:
        await f.write(content)

    doc = Document(
        id=doc_id,
        asset_id=asset_id,
        name=file.filename or "document",
        file_path=str(file_path),
        content_type=file.content_type or "application/octet-stream",
        uploaded_by=current_user.id,
    )
    db.add(doc)
    await db.flush()
    return doc


@router.get("/{doc_id}/download", dependencies=[Depends(require_any_role)])
async def download_document(
    asset_id: uuid.UUID, doc_id: uuid.UUID, db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(Document).where(Document.id == doc_id, Document.asset_id == asset_id)
    )
    doc = result.scalar_one_or_none()
    if not doc or not Path(doc.file_path).exists():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found.")
    return FileResponse(doc.file_path, media_type=doc.content_type, filename=doc.name)
