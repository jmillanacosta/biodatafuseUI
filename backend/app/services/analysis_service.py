import asyncio
from pathlib import Path
import pandas as pd
from .graph_service import GraphService
from pyBiodatafuse.analyzer.summarize import BioGraph

from .. import models
from sqlalchemy.ext.asyncio import AsyncSession
import matplotlib.pyplot as plt


def _label_nodes(pygraph):
    for node_id, data in pygraph.nodes(data=True):
        if "labels" not in data and "label" in data:
            data["labels"] = data["label"]
        elif "labels" not in data:
            data["labels"] = "Unknown"


def _build_summary_sync(annotation, graph_dir):
    pygraph, error = GraphService.create_pygraph(annotation, graph_dir)
    if error:
        return None, f"Graph error: {error}"

    _label_nodes(pygraph)
    graph_obj = BioGraph(graph=pygraph)
    return {"summary_html": graph_obj.graph_summary}, None


def _build_node_plot_sync(annotation, graph_dir):
    pygraph, error = GraphService.create_pygraph(annotation, graph_dir)
    if error:
        return None, f"Graph error: {error}"

    _label_nodes(pygraph)
    graph_obj = BioGraph(graph=pygraph)
    data = graph_obj.count_nodes_by_data_source(plot=False)
    grouped = data.groupby(['node_type', 'node_source'])['count'].sum().unstack().fillna(0)

    fig, ax = plt.subplots(figsize=(10, 6))
    grouped.plot(kind='bar', stacked=True, ax=ax)
    ax.set_title("Node Count by Source")
    ax.set_xlabel("Node Type")
    ax.set_ylabel("Count")
    ax.legend(title="Source", bbox_to_anchor=(1.05, 1), loc='upper left')
    plt.tight_layout()

    return fig, None


def _build_edge_plot_sync(annotation, graph_dir):
    pygraph, error = GraphService.create_pygraph(annotation, graph_dir)
    if error:
        return None, f"Graph error: {error}"

    _label_nodes(pygraph)
    graph_obj = BioGraph(graph=pygraph)
    data = graph_obj.count_edge_by_data_source(plot=False)
    grouped = data.groupby(['edge_type', 'edge_source'])['count'].sum().unstack().fillna(0)

    fig, ax = plt.subplots(figsize=(10, 6))
    grouped.plot(kind='bar', stacked=True, ax=ax)
    ax.set_title("Edge Count by Source")
    ax.set_xlabel("Edge Type")
    ax.set_ylabel("Count")
    ax.legend(title="Source", bbox_to_anchor=(1.05, 1), loc='upper left')
    plt.tight_layout()

    return fig, None


class AnalysisService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_graph_summary(self, annotation: models.Annotation, graph_dir: Path):
        try:
            loop = asyncio.get_running_loop()
            return await loop.run_in_executor(None, _build_summary_sync, annotation, graph_dir)
        except Exception as e:
            return None, {"message": f"Error generating graph summary: {str(e)}"}

    async def plot_node_counts(self, annotation: models.Annotation, graph_dir: Path):
        try:
            loop = asyncio.get_running_loop()
            return await loop.run_in_executor(None, _build_node_plot_sync, annotation, graph_dir)
        except Exception as e:
            return None, {"message": f"Error generating node counts: {str(e)}"}

    async def plot_edge_counts(self, annotation: models.Annotation, graph_dir: Path):
        try:
            loop = asyncio.get_running_loop()
            return await loop.run_in_executor(None, _build_edge_plot_sync, annotation, graph_dir)
        except Exception as e:
            return None, {"message": f"Error generating edge counts: {str(e)}"}
