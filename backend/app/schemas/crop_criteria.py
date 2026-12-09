from pydantic import BaseModel, Field


class CropCriteriaBase(BaseModel):
    crop_label: str = Field(..., min_length=2, max_length=128)
    ph_s1_min: float = Field(..., ge=0.0, le=14.0)
    ph_s1_max: float = Field(..., ge=0.0, le=14.0)
    ph_s2_min: float | None = Field(default=None, ge=0.0, le=14.0)
    ph_s2_max: float | None = Field(default=None, ge=0.0, le=14.0)
    ph_s3_min: float | None = Field(default=None, ge=0.0, le=14.0)
    ph_s3_max: float | None = Field(default=None, ge=0.0, le=14.0)

    n_s1_min: float = Field(..., ge=0.0)
    n_s2_min: float | None = Field(default=None, ge=0.0)
    n_s3_min: float | None = Field(default=None, ge=0.0)

    p_s1_min: float = Field(..., ge=0.0)
    p_s2_min: float | None = Field(default=None, ge=0.0)
    p_s3_min: float | None = Field(default=None, ge=0.0)

    k_s1_min: float = Field(..., ge=0.0)
    k_s2_min: float | None = Field(default=None, ge=0.0)
    k_s3_min: float | None = Field(default=None, ge=0.0)

    source_reference: str = Field(
        default="Input Pengguna / Pakar", min_length=2, max_length=255
    )


class CropCriteriaCreate(CropCriteriaBase):
    crop_key: str | None = Field(default=None, max_length=64)


class CropCriteriaUpdate(BaseModel):
    crop_label: str | None = Field(default=None, min_length=2, max_length=128)
    ph_s1_min: float | None = Field(default=None, ge=0.0, le=14.0)
    ph_s1_max: float | None = Field(default=None, ge=0.0, le=14.0)
    n_s1_min: float | None = Field(default=None, ge=0.0)
    p_s1_min: float | None = Field(default=None, ge=0.0)
    k_s1_min: float | None = Field(default=None, ge=0.0)
    source_reference: str | None = Field(default=None, min_length=2, max_length=255)


class CropCriteriaRead(CropCriteriaBase):
    id: int
    crop_key: str
    is_active: bool

    model_config = {"from_attributes": True}


class NutrientGapItem(BaseModel):
    param: str
    label: str
    current_value: float | None
    target_s1: str
    param_class: str
    status: str  # 'optimal' | 'needs_adjustment' | 'missing'
    gap_note: str


class CropCheckRequest(BaseModel):
    crop_key: str = Field(..., min_length=1, max_length=64)
    user_note: str | None = Field(default=None, max_length=500)


class CropCheckResponse(BaseModel):
    area_id: int
    crop_key: str
    crop_label: str
    suitability_class: str
    suitability_label: str
    limiting_factors: list[str]
    nutrient_gaps: list[NutrientGapItem]
    ai_response: str
    action_suggestions: list[str]
    source_reference: str
    interaction_id: int | None = None
    created_at: str


class CropInteractionRead(BaseModel):
    id: int
    area_id: int
    crop_key: str
    crop_label: str
    suitability_class: str
    limiting_factors: list[str]
    user_note: str | None
    ai_response: str
    created_at: str
