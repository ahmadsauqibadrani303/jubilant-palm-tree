import json
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, require_expert
from app.db.session import get_db
from app.models.crop_criteria import CropCriteria, CropInteraction
from app.models.user import User
from app.schemas.crop_criteria import (
    CropCheckRequest,
    CropCheckResponse,
    CropCriteriaCreate,
    CropCriteriaRead,
    CropCriteriaUpdate,
    CropInteractionRead,
)
from app.services.crop_service import (
    ensure_crop_tables,
    evaluate_crop_two_way,
    slugify_crop_key,
)
from app.services.hara_lookup import require_hara_feature

router = APIRouter(tags=["crops"])


@router.get("/api/v1/crops", response_model=list[CropCriteriaRead])
def list_crops(db: Annotated[Session, Depends(get_db)]) -> list[CropCriteria]:
    ensure_crop_tables(db)
    return list(
        db.scalars(
            select(CropCriteria)
            .where(CropCriteria.is_active.is_(True))
            .order_by(CropCriteria.id)
        ).all()
    )


@router.post(
    "/api/v1/crops",
    response_model=CropCriteriaRead,
    status_code=status.HTTP_201_CREATED,
)
def create_crop(
    payload: CropCriteriaCreate,
    current_user: Annotated[User, Depends(require_expert)],
    db: Annotated[Session, Depends(get_db)],
) -> CropCriteria:
    ensure_crop_tables(db)
    crop_key = slugify_crop_key(payload.crop_key or payload.crop_label)

    existing = db.scalar(select(CropCriteria).where(CropCriteria.crop_key == crop_key))
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Komoditas '{payload.crop_label}' ({crop_key}) sudah terdaftar.",
        )

    data = payload.model_dump(exclude={"crop_key"})
    crop = CropCriteria(
        crop_key=crop_key,
        **data,
        created_by_user_id=current_user.id,
    )
    db.add(crop)
    db.commit()
    db.refresh(crop)
    return crop


@router.patch("/api/v1/crops/{crop_key}", response_model=CropCriteriaRead)
def update_crop(
    crop_key: str,
    payload: CropCriteriaUpdate,
    current_user: Annotated[User, Depends(require_expert)],
    db: Annotated[Session, Depends(get_db)],
) -> CropCriteria:
    ensure_crop_tables(db)
    crop = db.scalar(select(CropCriteria).where(CropCriteria.crop_key == crop_key))
    if crop is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Komoditas tidak ditemukan.",
        )

    changes = payload.model_dump(exclude_unset=True)
    if not changes:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Tidak ada perubahan yang dikirim.",
        )

    for field, value in changes.items():
        setattr(crop, field, value)

    db.commit()
    db.refresh(crop)
    return crop


@router.post(
    "/api/v1/hara/areas/{area_id}/crop-check",
    response_model=CropCheckResponse,
    status_code=status.HTTP_201_CREATED,
)
def check_crop_for_area(
    area_id: int,
    payload: CropCheckRequest,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> CropCheckResponse:
    ensure_crop_tables(db)
    area = require_hara_feature(db, area_id)

    crop = db.scalar(
        select(CropCriteria).where(
            CropCriteria.crop_key == payload.crop_key,
            CropCriteria.is_active.is_(True),
        )
    )
    if crop is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Komoditas '{payload.crop_key}' tidak ditemukan di basis pengetahuan.",
        )

    result = evaluate_crop_two_way(area, crop, user_note=payload.user_note)

    interaction = CropInteraction(
        area_id=area_id,
        user_id=current_user.id,
        crop_key=crop.crop_key,
        crop_label=crop.crop_label,
        suitability_class=result.suitability_class,
        limiting_factors=json.dumps(result.limiting_factors),
        user_note=payload.user_note,
        ai_response=result.ai_response,
    )
    db.add(interaction)
    db.commit()
    db.refresh(interaction)

    result.interaction_id = interaction.id
    return result


@router.get(
    "/api/v1/hara/areas/{area_id}/crop-checks",
    response_model=list[CropInteractionRead],
)
def list_crop_checks_for_area(
    area_id: int,
    db: Annotated[Session, Depends(get_db)],
) -> list[CropInteractionRead]:
    ensure_crop_tables(db)
    require_hara_feature(db, area_id)

    rows = db.scalars(
        select(CropInteraction)
        .where(CropInteraction.area_id == area_id)
        .order_by(CropInteraction.created_at.desc(), CropInteraction.id.desc())
        .limit(10)
    ).all()

    results: list[CropInteractionRead] = []
    for row in rows:
        try:
            lim = json.loads(row.limiting_factors) if row.limiting_factors else []
        except Exception:
            lim = []
        results.append(
            CropInteractionRead(
                id=row.id,
                area_id=row.area_id,
                crop_key=row.crop_key,
                crop_label=row.crop_label,
                suitability_class=row.suitability_class,
                limiting_factors=lim,
                user_note=row.user_note,
                ai_response=row.ai_response,
                created_at=row.created_at.isoformat(),
            )
        )
    return results
