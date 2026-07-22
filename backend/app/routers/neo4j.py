import logging
from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from ..services.neo4j_service import Neo4jService

from ..database import get_db
from ..dependencies import get_owned_identifier_set
from ..schemas import Neo4jConnectionRequest

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/visualize&analysis", tags=["Visualization"])

@router.post("/neo4j/{set_id}")
async def neo4j_visualization(
    set_id: int,
    request: Neo4jConnectionRequest,
    identifier_set=Depends(get_owned_identifier_set),
    db: AsyncSession = Depends(get_db),
):
    from ..models import Annotation
    result = await db.execute(
        select(Annotation).where(Annotation.identifier_set_id == set_id)
    )
    annotation = result.scalar_one_or_none()

    if not annotation or not annotation.combined_df:
        raise HTTPException(status_code=404, detail="Processed annotation not found.")

    graph_dir = Path(f"./data/processed/{set_id}")
    neo4j_service = Neo4jService(db)
    result = await neo4j_service.load_graph_into_neo4j(
        annotation, graph_dir, uri=request.uri, username=request.username, password=request.password
    )

    if result["success"]:
        return {"message": result["message"]}

    logger.warning(f"Neo4j load failed for set {set_id}: {result['message']}")
    raise HTTPException(status_code=502, detail=result["message"])
