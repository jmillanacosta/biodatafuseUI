from pathlib import Path
from sqlalchemy import select
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from ..database import get_db
from ..dependencies import get_owned_identifier_set
from ..services.analysis_service import AnalysisService
from ..models import Annotation
import matplotlib
matplotlib.use("Agg")  # headless: rendering happens off the main thread
import matplotlib.pyplot as plt
import io
import base64
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/visualize&analysis", tags=["Analysis"])

async def _get_annotation(db: AsyncSession, set_id: int) -> Annotation:
    """Most recent annotation for an identifier set the caller already owns."""
    result = await db.execute(
        select(Annotation)
        .where(Annotation.identifier_set_id == set_id)
        .order_by(Annotation.id.desc())
    )
    annotation = result.scalars().first()
    if not annotation:
        raise HTTPException(status_code=404, detail="Processed annotation not found.")
    return annotation


def fig_to_base64(fig):
    buf = io.BytesIO()
    fig.savefig(buf, format="png", bbox_inches="tight")
    plt.close(fig)
    buf.seek(0)
    return base64.b64encode(buf.read()).decode('utf-8')

@router.get("/summary/{set_id}")
async def get_graph_summary(
    set_id: int,
    identifier_set=Depends(get_owned_identifier_set),
    db: AsyncSession = Depends(get_db),
):
    annotation = await _get_annotation(db, set_id)

    analysis_service = AnalysisService(db)
    summary, error = await analysis_service.get_graph_summary(
        annotation, Path(f"./data/processed/{set_id}")
    )
    if error:
        logger.error("Graph summary failed for set %s: %s", set_id, error)
        raise HTTPException(status_code=500, detail="Could not generate graph summary.")
    return {"summary_html": summary["summary_html"]}

@router.get("/nodes/{set_id}")
async def get_node_counts(
    set_id: int,
    identifier_set=Depends(get_owned_identifier_set),
    db: AsyncSession = Depends(get_db),
):
    annotation = await _get_annotation(db, set_id)

    analysis_service = AnalysisService(db)
    fig, error = await analysis_service.plot_node_counts(
        annotation, Path(f"./data/processed/{set_id}")
    )
    if error:
        logger.error("Node count plot failed for set %s: %s", set_id, error)
        raise HTTPException(status_code=500, detail="Could not generate node distribution.")
    return {"image": fig_to_base64(fig)}


@router.get("/edges/{set_id}")
async def get_edge_counts(
    set_id: int,
    identifier_set=Depends(get_owned_identifier_set),
    db: AsyncSession = Depends(get_db),
):
    annotation = await _get_annotation(db, set_id)

    analysis_service = AnalysisService(db)
    fig, error = await analysis_service.plot_edge_counts(
        annotation, Path(f"./data/processed/{set_id}")
    )
    if error:
        logger.error("Edge count plot failed for set %s: %s", set_id, error)
        raise HTTPException(status_code=500, detail="Could not generate edge distribution.")
    return {"image": fig_to_base64(fig)}
