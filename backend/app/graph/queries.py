"""
Cypher query templates for common graph operations.

Centralizes all Cypher queries to avoid string concatenation and SQL injection risks.
"""

from __future__ import annotations


class CypherQueries:
    """Collection of parameterized Cypher query templates."""

    # ── User Operations ──

    CREATE_USER = """
    MERGE (u:User {id: $user_id})
    ON CREATE SET u.name = $name, u.email = $email, u.created_at = datetime()
    ON MATCH SET u.name = $name, u.email = $email
    RETURN u
    """

    GET_USER = """
    MATCH (u:User {id: $user_id})
    RETURN u
    """

    GET_USER_WITH_PREFERENCES = """
    MATCH (u:User {id: $user_id})
    OPTIONAL MATCH (u)-[hi:HAS_INTEREST]->(i:Interest)
    OPTIONAL MATCH (u)-[hs:HAS_STYLE]->(s:TravelStyle)
    RETURN u, collect({interest: i.tag, weight: hi.weight}) AS interests,
           collect({style: s.name, weight: hs.weight}) AS styles
    """

    # ── Interest / Style Operations ──

    ADD_INTEREST = """
    MATCH (u:User {id: $user_id})
    MERGE (i:Interest {tag: $tag})
    MERGE (u)-[rel:HAS_INTEREST {tag: $tag}]->(i)
    ON CREATE SET rel.weight = $weight
    ON MATCH SET rel.weight = $weight
    RETURN rel
    """

    ADD_TRAVEL_STYLE = """
    MATCH (u:User {id: $user_id})
    MERGE (s:TravelStyle {name: $style})
    MERGE (u)-[rel:HAS_STYLE {style: $style}]->(s)
    ON CREATE SET rel.weight = $weight
    ON MATCH SET rel.weight = $weight
    RETURN rel
    """

    # ── Attraction Operations ──

    CREATE_ATTRACTION = """
    MERGE (a:Attraction {id: $attraction_id})
    ON CREATE SET a.name = $name, a.category = $category,
                  a.location = $location, a.price_range = $price,
                  a.rating = $rating, a.duration_hours = $duration,
                  a.tags = $tags, a.lat = $lat, a.lon = $lon
    RETURN a
    """

    LINK_USER_TO_ATTRACTION = """
    MATCH (u:User {id: $user_id})
    MATCH (a:Attraction {id: $attraction_id})
    MERGE (u)-[rel:RATED {score: $score}]->(a)
    ON CREATE SET rel.date = date()
    ON MATCH SET rel.score = $score
    RETURN rel
    """

    # ── Collaborative Filtering Queries ──

    FIND_SIMILAR_USERS = """
    MATCH (u1:User {id: $user_id})-[:RATED]->(a:Attraction)<-[:RATED]-(u2:User)
    WITH u2, count(a) AS common,
         sum(case when u2.rating > 3 then 1 else 0 end) AS positive
    RETURN u2.id AS user_id, positivetoFloat(common) AS similarity_score
    ORDER BY similarity_score DESC
    LIMIT $limit
    """

    GET_USER_RATINGS_VECTOR = """
    MATCH (u:User {id: $user_id})-[:RATED]->(a:Attraction)
    RETURN a.id AS attraction_id, u.score AS rating
    """

    GET_COMMON_ATTRACTIONS = """
    MATCH (u1:User {id: $user_id1})-[:RATED]->(a:Attraction)<-[:RATED]-(u2:User {id: $user_id2})
    RETURN a.id AS attraction_id, a.name AS name,
           u1.score AS rating1, u2.score AS rating2
    """

    # ── Recommendation Queries ──

    GET_SIMILAR_ATTRACTIONS = """
    MATCH (a1:Attraction {id: $attraction_id})<-[:RATED]-(u:User)-[:RATED]->(a2:Attraction)
    WHERE a2 <> a1
    WITH a2, count(u) AS co_raters, sum(u.score) AS total_score
    RETURN a2.id AS attraction_id, a2.name AS name,
           a2.category AS category, a2.price_range AS price,
           a2.tags AS tags, toFloat(total_score) / co_raters AS predicted_rating
    ORDER BY predicted_rating DESC
    LIMIT $limit
    """

    GET_DESTINATION_ATTRACTIONS = """
    MATCH (a:Attraction)
    WHERE toLower(a.location) CONTAINS toLower($location)
       OR toLower(a.name) CONTAINS toLower($location)
    RETURN a.id AS id, a.name AS name, a.category AS category,
           a.location AS location, a.price_range AS price_range,
           a.rating AS rating, a.duration_hours AS duration_hours,
           a.tags AS tags
    """
