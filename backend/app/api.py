from fastapi import APIRouter
from .routers import (
    auth,
    identifiers,
    datasources,
    cytoscape,
    neo4j,
    graphdb,
    analysis,
    rdf,
)

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/api")
api_router.include_router(identifiers.router, prefix="/api")
api_router.include_router(datasources.router, prefix="/api")
api_router.include_router(cytoscape.router, prefix="/api")
api_router.include_router(neo4j.router, prefix="/api")
api_router.include_router(graphdb.router, prefix="/api")
api_router.include_router(analysis.router, prefix="/api")
api_router.include_router(rdf.router, prefix="/api")


# Health check endpoint
@api_router.get("/health")
async def health_check():
    return {"status": "healthy", "version": "1.0.0"}