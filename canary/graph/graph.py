"""
canary.graph.graph
==================
KnowledgeGraph — central data structure for the Canary system.

Development backend: NetworkX (in-memory, no persistence)
Production backend:  Neo4j Aura Enterprise

The knowledge graph is never reset. Every entity and relationship
accumulates over time, preserving the full temporal history of the
monitored signal landscape.

See: https://github.com/Bodhi8/canary/issues/8 for Neo4j backend implementation.
"""
from __future__ import annotations

from loguru import logger


class KnowledgeGraph:
    """
    Central knowledge graph for the Canary system.

    Parameters
    ----------
    backend : str
        'networkx' for in-memory development graph.
        'neo4j' for production (requires Neo4j connection config).

    Example
    -------
    >>> from canary.graph import KnowledgeGraph
    >>> from canary.ingest import ArxivStream
    >>> graph = KnowledgeGraph(backend='networkx')
    >>> graph.ingest(ArxivStream(categories=['cs.AI'], lookback_days=7))
    >>> print(f"Nodes: {graph.node_count}, Edges: {graph.edge_count}")
    """

    def __init__(self, backend: str = "networkx"):
        self.backend = backend
        if backend == "networkx":
            import networkx as nx
            self._graph = nx.DiGraph()
            logger.info("[graph] Initialized NetworkX dev backend")
        elif backend == "neo4j":
            raise NotImplementedError(
                "Neo4j backend not yet implemented. "
                "See https://github.com/Bodhi8/canary/issues/8"
            )
        else:
            raise ValueError(f"Unknown backend '{backend}'. Use 'networkx' or 'neo4j'.")

    def ingest(self, stream) -> "KnowledgeGraph":
        """
        Ingest all records from a signal stream into the graph.

        Parameters
        ----------
        stream : BaseStream
            Any Canary signal stream connector.

        Returns
        -------
        KnowledgeGraph
            Self, for method chaining.
        """
        count = 0
        for record in stream.stream():
            self._graph.add_node(
                record.id,
                source=record.source,
                domain=record.domain,
                timestamp=str(record.timestamp),
                text_preview=record.text[:200],
                **{k: v for k, v in record.structured.items()
                   if isinstance(v, (str, int, float, bool))}
            )
            count += 1

        logger.info(f"[graph] Ingested {count} records from '{stream.source_name}'")
        return self

    def get_clusters(
        self,
        min_size: int = 5,
        emerging_only: bool = False,
    ) -> list:
        """
        Return concept clusters from the knowledge graph.

        Stub: returns empty list. Full implementation uses Leiden
        community detection. See canary.graph.community.
        """
        logger.warning(
            "[graph] get_clusters() is not yet implemented. "
            "See https://github.com/Bodhi8/canary/issues/9"
        )
        return []

    def add_edge(self, source_id: str, target_id: str,
                  relationship_type: str, **properties) -> None:
        """Add a typed, weighted relationship edge."""
        self._graph.add_edge(
            source_id, target_id,
            relationship_type=relationship_type,
            **properties
        )

    @property
    def node_count(self) -> int:
        return self._graph.number_of_nodes()

    @property
    def edge_count(self) -> int:
        return self._graph.number_of_edges()

    def __repr__(self) -> str:
        return (
            f"KnowledgeGraph(backend='{self.backend}', "
            f"nodes={self.node_count}, edges={self.edge_count})"
        )
