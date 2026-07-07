"""
Neo4j graph driver management with connection pooling.

Provides singleton access to the Neo4j driver instance, with lifecycle
management for startup and shutdown.
"""

from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

from neo4j import GraphDatabase, Driver, Session

from app.config import settings

_logger = logging.getLogger(__name__)

_driver: Optional[Driver] = None


def get_graph_driver() -> Driver:
    """Get or create the singleton Neo4j driver."""
    global _driver
    if _driver is None:
        _driver = GraphDatabase.driver(
            uri=settings.neo4j_uri,
            auth=(settings.neo4j_user, settings.neo4j_password),
            database=settings.neo4j_database,
        )
        _logger.info("Neo4j driver connected to %s", settings.neo4j_uri)
    return _driver


def close_graph_driver() -> None:
    """Close the Neo4j driver connection pool."""
    global _driver
    if _driver is not None:
        _driver.close()
        _driver = None
        _logger.info("Neo4j driver disconnected")


def execute_read(query: str, parameters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
    """Execute a read-only Cypher query and return results.

    Args:
        query: Cypher query string (MATCH/RETURN, no mutations).
        parameters: Parameter dict for query placeholders.

    Returns:
        List of result row dicts.
    """
    driver = get_graph_driver()
    params = parameters or {}
    results = []

    with driver.session(database=settings.neo4j_database) as session:
        result = session.run(query, params)
        records = list(result)
        keys = result.keys()
        for record in records:
            row = {}
            for key in keys:
                value = record[key]
                # Convert Neo4j types to Python-native
                if hasattr(value, 'to_dict'):
                    row[key] = value.to_dict()
                elif hasattr(value, '__iter__') and not isinstance(value, (str, bytes)):
                    row[key] = list(value)
                else:
                    row[key] = value
            results.append(row)

    return results


def execute_write(query: str, parameters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
    """Execute a write Cypher query (CREATE/MERGE/SET/DELETE) and return results.

    Uses a write transaction for safety.
    """
    driver = get_graph_driver()
    params = parameters or {}
    results = []

    def _execute(tx):
        result = tx.run(query, params)
        records = list(result)
        keys = result.keys()
        return [
            {key: records[i][key] for key in keys}
            for i in range(len(records))
        ]

    with driver.session(database=settings.neo4j_database) as session:
        results = session.execute_write(_execute)

    return results
