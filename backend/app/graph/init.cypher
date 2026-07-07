# Neo4j initialization script — creates indexes and constraints

# Unique constraints
CREATE CONSTRAINT attraction_id_unique IF NOT EXISTS
FOR (a:Attraction) REQUIRE a.id IS UNIQUE;

CREATE CONSTRAINT user_id_unique IF NOT EXISTS
FOR (u:User) REQUIRE u.id IS UNIQUE;

CREATE CONSTRAINT interest_tag_unique IF NOT EXISTS
FOR (i:Interest) REQUIRE i.tag IS UNIQUE;

CREATE CONSTRAINT style_name_unique IF NOT EXISTS
FOR (s:TravelStyle) REQUIRE s.name IS UNIQUE;

# Indexes for common queries
CREATE INDEX attraction_location IF NOT EXISTS
FOR (a:Attraction) ON (a.location);

CREATE INDEX attraction_category IF NOT EXISTS
FOR (a:Attraction) ON (a.category);

CREATE INDEX attraction_rating IF NOT EXISTS
FOR (a:Attraction) ON (a.rating);
