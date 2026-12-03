
import hashlib
import warnings

from io import BytesIO
from uuid import UUID, uuid4

from PIL import Image, UnidentifiedImageError

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    UploadFile,
    File,
    Form,
    Response
)

from app.core.security import get_current_user
from app.core.permissions import get_owned_case
from app.core.supabase import create_admin_client


router = APIRouter(
    prefix="/api/cases",
    tags=["Evidence Management"]
)

BUCKET = "evidence"
MAX_FILE_SIZE = 5 * 1024 * 1024
MAX_IMAGES = 6

ALLOWED_CHANNELS = {
    "call", "zalo", "sms", "facebook",
    "bank", "ewallet", "app", "other"
}

ALLOWED_TYPES = {
    "screenshot", "receipt", "call_log"
}

EVIDENCE_FIELDS = (
    "evidence_id,case_id,channel,type,status,"
    "mime,size_bytes,sha256,label,"
    "ocr_text_masked,uploaded_at"
)


# 1. VALIDATE IMAGE
def validate_image(content: bytes):

    if not content:
        raise HTTPException(
            status_code=400,
            detail="Empty file"
        )

    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File exceeds 5 MB"
        )

    try:
        with warnings.catch_warnings():

            warnings.simplefilter(
                "error",
                Image.DecompressionBombWarning
            )

            with Image.open(BytesIO(content)) as image:

                image_format = image.format

                if image.width * image.height > 25000000:
                    raise HTTPException(
                        status_code=413,
                        detail="Image resolution too large"
                    )

                image.verify()

            with Image.open(BytesIO(content)) as image:
                image.load()

    except HTTPException:
        raise

    except (
        UnidentifiedImageError,
        OSError,
        ValueError,
        Image.DecompressionBombError,
        Image.DecompressionBombWarning
    ):
        raise HTTPException(
            status_code=415,
            detail="Invalid image file"
        )

    if image_format == "PNG":
        return "image/png", "png"

    if image_format == "JPEG":
        return "image/jpeg", "jpg"

    raise HTTPException(
        status_code=415,
        detail="Only PNG and JPEG are supported"
    )


# 2. UPLOAD EVIDENCE
@router.post(
    "/{case_id}/evidence",
    status_code=201
)
def upload_evidence(
    case_id: UUID,
    file: UploadFile = File(...),
    channel: str = Form("other"),
    type: str = Form("screenshot"),
    current_user: dict = Depends(get_current_user)
):

    get_owned_case(
        str(case_id),
        current_user["user_id"],
        require_editable=True
    )

    if channel not in ALLOWED_CHANNELS:
        raise HTTPException(
            status_code=422,
            detail="Invalid evidence channel"
        )

    if type not in ALLOWED_TYPES:
        raise HTTPException(
            status_code=422,
            detail="Invalid evidence type"
        )

    content = file.file.read(MAX_FILE_SIZE + 1)

    mime, extension = validate_image(content)

    admin = create_admin_client()

    existing = (
        admin.table("evidence")
        .select("evidence_id", count="exact")
        .eq("case_id", str(case_id))
        .neq("type", "text_note")
        .execute()
    )

    if existing.count >= MAX_IMAGES:
        raise HTTPException(
            status_code=409,
            detail="Maximum 6 images per case"
        )

    evidence_id = str(uuid4())

    storage_key = (
        f"{case_id}/{evidence_id}.{extension}"
    )

    checksum = hashlib.sha256(content).hexdigest()

    try:
        admin.storage.from_(BUCKET).upload(
            path=storage_key,
            file=content,
            file_options={
                "content-type": mime,
                "upsert": "false"
            }
        )

    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Storage upload failed"
        )

    data = {
        "evidence_id": evidence_id,
        "case_id": str(case_id),
        "channel": channel,
        "type": type,
        "status": "uploaded",
        "storage_key": storage_key,
        "sha256": checksum,
        "mime": mime,
        "size_bytes": len(content)
    }

    try:
        result = (
            admin.table("evidence")
            .insert(data)
            .execute()
        )

        if not result.data:
            raise RuntimeError("Insert failed")

    except Exception:

        # Compensating cleanup
        try:
            admin.storage.from_(BUCKET).remove(
                [storage_key]
            )
        except Exception:
            pass

        raise HTTPException(
            status_code=503,
            detail="Unable to save evidence"
        )

    return {
        key: value
        for key, value in result.data[0].items()
        if key != "storage_key"
    }


# 3. LIST EVIDENCE
@router.get("/{case_id}/evidence")
def list_evidence(
    case_id: UUID,
    current_user: dict = Depends(get_current_user)
):

    get_owned_case(
        str(case_id),
        current_user["user_id"]
    )

    admin = create_admin_client()

    result = (
        admin.table("evidence")
        .select(EVIDENCE_FIELDS)
        .eq("case_id", str(case_id))
        .order("uploaded_at", desc=True)
        .execute()
    )

    return {
        "items": result.data,
        "total": len(result.data)
    }


# 4. DOWNLOAD EVIDENCE
@router.get("/{case_id}/evidence/{evidence_id}")
def download_evidence(
    case_id: UUID,
    evidence_id: UUID,
    current_user: dict = Depends(get_current_user)
):

    get_owned_case(
        str(case_id),
        current_user["user_id"]
    )

    admin = create_admin_client()

    result = (
        admin.table("evidence")
        .select("storage_key,mime")
        .eq("case_id", str(case_id))
        .eq("evidence_id", str(evidence_id))
        .limit(1)
        .execute()
    )

    if not result.data:
        raise HTTPException(
            status_code=404,
            detail="Evidence not found"
        )

    evidence = result.data[0]

    if not evidence["storage_key"]:
        raise HTTPException(
            status_code=404,
            detail="Evidence file not found"
        )

    try:
        content = admin.storage.from_(BUCKET).download(
            evidence["storage_key"]
        )

    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Unable to retrieve evidence"
        )

    return Response(
        content=content,
        media_type=evidence["mime"],
        headers={
            "Cache-Control": "private, no-store",
            "X-Content-Type-Options": "nosniff"
        }
    )
