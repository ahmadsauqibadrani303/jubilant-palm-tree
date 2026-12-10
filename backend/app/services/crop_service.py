import re
from datetime import UTC, datetime
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.base import Base
from app.models.crop_criteria import CropCriteria, CropInteraction
from app.models.user import User
from app.schemas.crop_criteria import (
    CropCheckResponse,
    NutrientGapItem,
)
from app.schemas.hara import HaraFeature

DEFAULT_CROP_SEEDS = [
    {
        "crop_key": "jagung",
        "crop_label": "Jagung",
        "ph_s1_min": 6.0,
        "ph_s1_max": 7.0,
        "ph_s2_min": 5.5,
        "ph_s2_max": 6.0,
        "ph_s3_min": 5.0,
        "ph_s3_max": 5.5,
        "n_s1_min": 4.0,
        "n_s2_min": 3.0,
        "n_s3_min": 2.0,
        "p_s1_min": 15.0,
        "p_s2_min": 8.0,
        "p_s3_min": 5.0,
        "k_s1_min": 200.0,
        "k_s2_min": 100.0,
        "k_s3_min": 50.0,
        "source_reference": "Disertasi Djadja Subardja Sutaatmadja (IPB, 2005)",
    },
    {
        "crop_key": "kacang_tanah",
        "crop_label": "Kacang Tanah",
        "ph_s1_min": 6.0,
        "ph_s1_max": 7.0,
        "ph_s2_min": 5.5,
        "ph_s2_max": 6.0,
        "ph_s3_min": 5.0,
        "ph_s3_max": 5.5,
        "n_s1_min": 4.5,
        "n_s2_min": 3.5,
        "n_s3_min": 2.5,
        "p_s1_min": 16.0,
        "p_s2_min": 8.0,
        "p_s3_min": 6.0,
        "k_s1_min": 250.0,
        "k_s2_min": 120.0,
        "k_s3_min": 70.0,
        "source_reference": "Disertasi Djadja Subardja Sutaatmadja (IPB, 2005)",
    },
    {
        "crop_key": "kakao",
        "crop_label": "Kakao",
        "ph_s1_min": 6.0,
        "ph_s1_max": 7.0,
        "ph_s2_min": 5.0,
        "ph_s2_max": 6.0,
        "ph_s3_min": 4.0,
        "ph_s3_max": 5.0,
        "n_s1_min": 3.0,
        "n_s2_min": 2.0,
        "n_s3_min": 1.0,
        "p_s1_min": 12.0,
        "p_s2_min": 7.0,
        "p_s3_min": 5.0,
        "k_s1_min": 200.0,
        "k_s2_min": 100.0,
        "k_s3_min": 60.0,
        "source_reference": "Skripsi Lina Febriyanti (IPB, 2018)",
    },
    {
        "crop_key": "padi_sawah",
        "crop_label": "Padi Sawah",
        "ph_s1_min": 5.5,
        "ph_s1_max": 7.0,
        "ph_s2_min": 4.5,
        "ph_s2_max": 5.5,
        "ph_s3_min": 4.0,
        "ph_s3_max": 4.5,
        "n_s1_min": 4.0,
        "n_s2_min": 3.0,
        "n_s3_min": 2.0,
        "p_s1_min": 12.0,
        "p_s2_min": 7.0,
        "p_s3_min": 4.0,
        "k_s1_min": 150.0,
        "k_s2_min": 80.0,
        "k_s3_min": 40.0,
        "source_reference": "Djaenudin et al. / Balittanah (2011)",
    },
    {
        "crop_key": "padi_gogo",
        "crop_label": "Padi Gogo (Lahan Kering)",
        "ph_s1_min": 5.5,
        "ph_s1_max": 7.0,
        "ph_s2_min": 4.8,
        "ph_s2_max": 5.5,
        "ph_s3_min": 4.2,
        "ph_s3_max": 4.8,
        "n_s1_min": 3.5,
        "n_s2_min": 2.5,
        "n_s3_min": 1.5,
        "p_s1_min": 10.0,
        "p_s2_min": 6.0,
        "p_s3_min": 4.0,
        "k_s1_min": 150.0,
        "k_s2_min": 80.0,
        "k_s3_min": 40.0,
        "source_reference": "Djaenudin et al. / Balittanah (2011)",
    },
    {
        "crop_key": "cabai_merah",
        "crop_label": "Cabai Merah",
        "ph_s1_min": 5.5,
        "ph_s1_max": 7.0,
        "ph_s2_min": 5.0,
        "ph_s2_max": 5.5,
        "ph_s3_min": 4.5,
        "ph_s3_max": 5.0,
        "n_s1_min": 4.5,
        "n_s2_min": 3.5,
        "n_s3_min": 2.5,
        "p_s1_min": 15.0,
        "p_s2_min": 9.0,
        "p_s3_min": 6.0,
        "k_s1_min": 220.0,
        "k_s2_min": 120.0,
        "k_s3_min": 70.0,
        "source_reference": "Djaenudin et al. / Balittanah (2011)",
    },
    {
        "crop_key": "kedelai",
        "crop_label": "Kedelai",
        "ph_s1_min": 5.8,
        "ph_s1_max": 7.0,
        "ph_s2_min": 5.2,
        "ph_s2_max": 5.8,
        "ph_s3_min": 4.8,
        "ph_s3_max": 5.2,
        "n_s1_min": 4.0,
        "n_s2_min": 3.0,
        "n_s3_min": 2.0,
        "p_s1_min": 14.0,
        "p_s2_min": 8.0,
        "p_s3_min": 5.0,
        "k_s1_min": 200.0,
        "k_s2_min": 100.0,
        "k_s3_min": 60.0,
        "source_reference": "Djaenudin et al. / Balittanah (2011)",
    },
    {
        "crop_key": "ubi_kayu",
        "crop_label": "Ubi Kayu (Singkong)",
        "ph_s1_min": 5.2,
        "ph_s1_max": 7.0,
        "ph_s2_min": 4.5,
        "ph_s2_max": 5.2,
        "ph_s3_min": 4.0,
        "ph_s3_max": 4.5,
        "n_s1_min": 3.0,
        "n_s2_min": 2.0,
        "n_s3_min": 1.0,
        "p_s1_min": 10.0,
        "p_s2_min": 6.0,
        "p_s3_min": 4.0,
        "k_s1_min": 180.0,
        "k_s2_min": 90.0,
        "k_s3_min": 50.0,
        "source_reference": "Djaenudin et al. / Balittanah (2011)",
    },
    {
        "crop_key": "kopi_robusta",
        "crop_label": "Kopi Robusta",
        "ph_s1_min": 5.5,
        "ph_s1_max": 6.5,
        "ph_s2_min": 5.0,
        "ph_s2_max": 5.5,
        "ph_s3_min": 4.5,
        "ph_s3_max": 5.0,
        "n_s1_min": 3.5,
        "n_s2_min": 2.5,
        "n_s3_min": 1.5,
        "p_s1_min": 12.0,
        "p_s2_min": 7.0,
        "p_s3_min": 5.0,
        "k_s1_min": 180.0,
        "k_s2_min": 100.0,
        "k_s3_min": 60.0,
        "source_reference": "Djaenudin et al. / Balittanah (2011)",
    },
]

SUITABILITY_LABELS = {
    "S1": "Sangat Sesuai",
    "S2": "Cukup Sesuai",
    "S3": "Sesuai Marginal",
    "N": "Tidak Sesuai",
}


def slugify_crop_key(name: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "_", name.strip().lower()).strip("_")
    return slug or "komoditas_kustom"


def ensure_crop_tables(db: Session) -> None:
    Base.metadata.create_all(
        bind=db.get_bind(),
        tables=[User.__table__, CropCriteria.__table__, CropInteraction.__table__],
    )
    existing_keys = set(db.scalars(select(CropCriteria.crop_key)).all())
    missing = [seed for seed in DEFAULT_CROP_SEEDS if seed["crop_key"] not in existing_keys]
    if missing:
        for seed in missing:
            db.add(CropCriteria(**seed))
        db.commit()


def criteria_row_to_dict(
    row: CropCriteria,
) -> dict[str, tuple[float | None, float | None, float | None, float | None, float | None, float | None]]:
    ph_s2_min = row.ph_s2_min if row.ph_s2_min is not None else max(0.0, (row.ph_s1_min or 5.5) - 0.5)
    ph_s2_max = row.ph_s2_max if row.ph_s2_max is not None else row.ph_s1_min
    ph_s3_min = row.ph_s3_min if row.ph_s3_min is not None else max(0.0, ph_s2_min - 0.5)
    ph_s3_max = row.ph_s3_max if row.ph_s3_max is not None else ph_s2_min

    n_s1 = row.n_s1_min or 3.0
    n_s2 = row.n_s2_min if row.n_s2_min is not None else round(n_s1 * 0.75, 2)
    n_s3 = row.n_s3_min if row.n_s3_min is not None else round(n_s1 * 0.5, 2)

    p_s1 = row.p_s1_min or 12.0
    p_s2 = row.p_s2_min if row.p_s2_min is not None else round(p_s1 * 0.6, 2)
    p_s3 = row.p_s3_min if row.p_s3_min is not None else round(p_s1 * 0.4, 2)

    k_s1 = row.k_s1_min or 200.0
    k_s2 = row.k_s2_min if row.k_s2_min is not None else round(k_s1 * 0.5, 2)
    k_s3 = row.k_s3_min if row.k_s3_min is not None else round(k_s1 * 0.25, 2)

    return {
        "ph": (row.ph_s1_min, row.ph_s1_max, ph_s2_min, ph_s2_max, ph_s3_min, ph_s3_max),
        "n": (n_s1, None, n_s2, n_s1, n_s3, n_s2),
        "p": (p_s1, None, p_s2, p_s1, p_s3, p_s2),
        "k": (k_s1, None, k_s2, k_s1, k_s3, k_s2),
    }


def load_active_crop_criteria_map(db: Session | None) -> dict[str, dict[str, Any]]:
    if db is None:
        return {}
    try:
        ensure_crop_tables(db)
        rows = db.scalars(
            select(CropCriteria).where(CropCriteria.is_active.is_(True)).order_by(CropCriteria.id)
        ).all()
        return {
            row.crop_key: {
                "crop_label": row.crop_label,
                "criteria": criteria_row_to_dict(row),
                "source_reference": row.source_reference,
                "row": row,
            }
            for row in rows
        }
    except Exception:
        return {}


def evaluate_crop_two_way(
    area: HaraFeature,
    crop_row: CropCriteria,
    user_note: str | None = None,
) -> CropCheckResponse:
    from app.services.hara_diagnosis import classify_crop_param

    criteria_set = criteria_row_to_dict(crop_row)
    props = area.properties
    vals = {
        "ph": props.ph_rata2,
        "n": props.n_rata2,
        "p": props.p_rata2,
        "k": props.k_rata2,
    }
    labels = {
        "ph": "pH Tanah",
        "n": "Nitrogen (N)",
        "p": "Fosfor (P)",
        "k": "Kalium (K)",
    }
    classes_map = {1: "S1", 2: "S2", 3: "S3", 4: "N"}

    ranks: dict[str, int] = {}
    gaps: list[NutrientGapItem] = []
    suggestions: list[str] = []

    for param, criteria in criteria_set.items():
        val = vals[param]
        r = classify_crop_param(val, criteria)
        ranks[param] = r
        s1_min, s1_max = criteria[0], criteria[1]

        if param == "ph":
            target_str = f"{s1_min} – {s1_max}"
        else:
            target_str = f">= {s1_min}"

        if val is None or val <= -9000:
            gaps.append(
                NutrientGapItem(
                    param=param,
                    label=labels[param],
                    current_value=None,
                    target_s1=target_str,
                    param_class="N",
                    status="missing",
                    gap_note="Data tidak tersedia.",
                )
            )
            continue

        if r == 1:
            gaps.append(
                NutrientGapItem(
                    param=param,
                    label=labels[param],
                    current_value=round(val, 2),
                    target_s1=target_str,
                    param_class="S1",
                    status="optimal",
                    gap_note=f"Sudah optimal (memenuhi target S1 {target_str}).",
                )
            )
        else:
            if param == "ph":
                if s1_min is not None and val < s1_min:
                    diff = round(s1_min - val, 2)
                    note = f"Perlu dinaikkan +{diff} poin menuju batas minimal S1 ({s1_min})."
                    suggestions.append(
                        f"Lakukan pengapuran (dolomit/kapur pertanian) karena pH ({val:.2f}) berada di bawah target S1 {crop_row.crop_label} ({s1_min}–{s1_max})."
                    )
                elif s1_max is not None and val > s1_max:
                    diff = round(val - s1_max, 2)
                    note = f"Perlu diturunkan -{diff} poin menuju batas maksimal S1 ({s1_max})."
                    suggestions.append(
                        f"Tambahkan bahan organik / belerang terukur untuk menurunkan pH ({val:.2f}) menuju {s1_max}."
                    )
                else:
                    note = "Perlu penyesuaian keasaman tanah."
            else:
                diff = round((s1_min or 0.0) - val, 2)
                note = f"Kurang {diff} unit dari target minimal S1 ({s1_min})."
                if param == "n":
                    suggestions.append(
                        f"Tingkatkan Nitrogen dengan pupuk Urea / pupuk organik karena N saat ini ({val:.2f}) di bawah target S1 ({s1_min})."
                    )
                elif param == "p":
                    suggestions.append(
                        f"Tambahkan pupuk Fosfat (SP-36 / TSP) karena P saat ini ({val:.2f}) di bawah target S1 ({s1_min})."
                    )
                elif param == "k":
                    suggestions.append(
                        f"Tambahkan pupuk Kalium (KCl) karena K saat ini ({val:.2f}) di bawah target S1 ({s1_min})."
                    )

            gaps.append(
                NutrientGapItem(
                    param=param,
                    label=labels[param],
                    current_value=round(val, 2),
                    target_s1=target_str,
                    param_class=classes_map[r],
                    status="needs_adjustment",
                    gap_note=note,
                )
            )

    worst_rank = max(ranks.values())
    suitability_class = classes_map[worst_rank]
    suitability_label = SUITABILITY_LABELS[suitability_class]
    limiting_factors = (
        []
        if worst_rank == 1
        else sorted([param for param, rank in ranks.items() if rank == worst_rank])
    )

    area_name = area.properties.name or f"Area #{area.properties.id}"
    if suitability_class == "S1":
        ai_text = (
            f"Lahan {area_name} SANGAT SESUAI (S1) untuk ditanami {crop_row.crop_label}. "
            f"Seluruh parameter hara (pH, N, P, K) telah memenuhi kriteria optimal."
        )
    elif suitability_class == "S2":
        lim_str = ", ".join(labels[f] for f in limiting_factors)
        ai_text = (
            f"Lahan {area_name} CUKUP SESUAI (S2) untuk {crop_row.crop_label}. "
            f"Faktor pembatas utama (Hukum Liebig) adalah {lim_str}. Perhatikan saran perbaikan di bawah agar potensi hasil maksimal."
        )
    elif suitability_class == "S3":
        lim_str = ", ".join(labels[f] for f in limiting_factors)
        ai_text = (
            f"Lahan {area_name} SESUAI MARGINAL (S3) untuk {crop_row.crop_label}. "
            f"Faktor pembatas berat pada {lim_str}. Diperlukan pembenahan tanah/pemupukan terarah sebelum tanam."
        )
    else:
        lim_str = ", ".join(labels[f] for f in limiting_factors)
        ai_text = (
            f"Lahan {area_name} TIDAK SESUAI (N) secara alami untuk {crop_row.crop_label} "
            f"karena kendala kritis pada {lim_str}. Konfirmasi uji tanah lapangan dengan penyuluh sebelum menanam komoditas ini."
        )

    if user_note:
        ai_text += f" (Catatan Anda: '{user_note}' telah dicatat untuk tinjauan pakar)."

    return CropCheckResponse(
        area_id=int(area.properties.id),
        crop_key=crop_row.crop_key,
        crop_label=crop_row.crop_label,
        suitability_class=suitability_class,
        suitability_label=suitability_label,
        limiting_factors=limiting_factors,
        nutrient_gaps=gaps,
        ai_response=ai_text,
        action_suggestions=suggestions,
        source_reference=crop_row.source_reference,
        created_at=datetime.now(UTC).isoformat(),
    )
