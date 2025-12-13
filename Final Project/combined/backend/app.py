from flask import Flask, jsonify, request
from flask_cors import CORS
import os
from dotenv import load_dotenv
import math
import psycopg2
from psycopg2.extras import RealDictCursor
from mock_data import MOCK_ANIMALS

load_dotenv()

app = Flask(__name__)
CORS(app)

USE_MOCK_DATA = os.getenv("USE_MOCK_DATA", "True") == "True"


def get_db():
    if USE_MOCK_DATA:
        return None

    conn = psycopg2.connect(
        dbname=os.getenv("POSTGRES_DB", "postgres"),
        user=os.getenv("POSTGRES_USER", "postgres"),
        password=os.getenv("POSTGRES_PASSWORD", "postgres"),
        host=os.getenv("POSTGRES_HOST", "localhost"),
        port=os.getenv("POSTGRES_PORT", "5432")
    )
    return conn


def filter_mock_data(filter_type):
    """Filter mock data based on filter type"""
    if filter_type == "Reset":
        return MOCK_ANIMALS

    query = build_mock_query(filter_type)

    if not query:
        return MOCK_ANIMALS

    filtered = []
    for animal in MOCK_ANIMALS:
        if matches_query(animal, query):
            filtered.append(animal)

    return filtered


def matches_query(animal, query):
    for key, value in query.items():
        if key not in animal:
            return False

        if isinstance(value, dict):

            # Handle $in operator
            if "$in" in value and animal[key] not in value["$in"]:
                return False

            # Handle $gte and $lte operators
            if "$gte" in value:
                age = animal.get(key, 0)
                if age < value["$gte"]:
                    return False

            if "$lte" in value:
                age = animal.get(key, 0)
                if age > value["$lte"]:
                    return False

        elif animal[key] != value:
            return False

    return True


def build_mock_query(filter_type):
    if filter_type == "Water":
        return {
            "animal_type": "Dog",
            "breed": {
                "$in": [
                    "Labrador Retriever Mix",
                    "Chesapeake Bay Retriever",
                    "Newfoundland",
                ]
            },
            "sex_upon_outcome": "Intact Female",
            "age_upon_outcome_in_weeks": {"$gte": 26, "$lte": 156},
        }
    elif filter_type == "Mountain":
        return {
            "animal_type": "Dog",
            "breed": {
                "$in": [
                    "German Shepherd",
                    "Alaskan Malamute",
                    "Old English Sheepdog",
                    "Siberian Husky",
                    "Rottweiler",
                ]
            },
            "sex_upon_outcome": "Intact Male",
            "age_upon_outcome_in_weeks": {"$gte": 26, "$lte": 156},
        }
    elif filter_type == "Disaster":
        return {
            "animal_type": "Dog",
            "breed": {
                "$in": [
                    "Doberman Pinscher",
                    "German Shepherd",
                    "Golden Retriever",
                    "Bloodhound",
                    "Rottweiler",
                ]
            },
            "sex_upon_outcome": "Intact Male",
            "age_upon_outcome_in_weeks": {"$gte": 20, "$lte": 300},
        }
    else:  # Reset or default
        return {}


def build_postgres_query(filter_type):
    table_name = "aac_shelter_outcomes"
    base_query = f'SELECT * FROM "{table_name}"'
    conditions = []
    params = []
    
    if filter_type == "Water":
        conditions.append("animal_type = %s")
        params.append("Dog")
        conditions.append("breed IN %s")
        params.append(tuple(["Labrador Retriever Mix", "Chesapeake Bay Retriever", "Newfoundland"]))
        conditions.append("sex_upon_outcome = %s")
        params.append("Intact Female")
        conditions.append("CAST(age_upon_outcome_in_weeks AS FLOAT) >= %s")
        params.append(26)
        conditions.append("CAST(age_upon_outcome_in_weeks AS FLOAT) <= %s")
        params.append(156)
    elif filter_type == "Mountain":
        conditions.append("animal_type = %s")
        params.append("Dog")
        conditions.append("breed IN %s")
        params.append(tuple(["German Shepherd", "Alaskan Malamute", "Old English Sheepdog", "Siberian Husky", "Rottweiler"]))
        conditions.append("sex_upon_outcome = %s")
        params.append("Intact Male")
        conditions.append("CAST(age_upon_outcome_in_weeks AS FLOAT) >= %s")
        params.append(26)
        conditions.append("CAST(age_upon_outcome_in_weeks AS FLOAT) <= %s")
        params.append(156)
    elif filter_type == "Disaster":
        conditions.append("animal_type = %s")
        params.append("Dog")
        conditions.append("breed IN %s")
        params.append(tuple(["Doberman Pinscher", "German Shepherd", "Golden Retriever", "Bloodhound", "Rottweiler"]))
        conditions.append("sex_upon_outcome = %s")
        params.append("Intact Male")
        conditions.append("CAST(age_upon_outcome_in_weeks AS FLOAT) >= %s")
        params.append(20)
        conditions.append("CAST(age_upon_outcome_in_weeks AS FLOAT) <= %s")
        params.append(300)
    
    if conditions:
        base_query += " WHERE " + " AND ".join(conditions)
    
    return base_query, params


def calculate_distance(lat1, lon1, lat2, lon2):
    R = 6371  # Earth's radius in kilometers

    lat1_rad = math.radians(lat1)
    lat2_rad = math.radians(lat2)
    delta_lat = math.radians(lat2 - lat1)
    delta_lon = math.radians(lon2 - lon1)

    a = (
        math.sin(delta_lat / 2) ** 2
        + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(delta_lon / 2) ** 2
    )
    c = 2 * math.asin(math.sqrt(a))

    return R * c


@app.route("/api/health", methods=["GET"])
def health_check():
    try:
        if not USE_MOCK_DATA:
            conn = get_db()
            cur = conn.cursor()
            cur.execute("SELECT 1")
            cur.close()
            conn.close()
        return jsonify({"status": "healthy", "message": "Backend is running"}), 200
    except Exception as e:
        return jsonify({"status": "unhealthy", "error": str(e)}), 500


@app.route("/api/animals", methods=["GET"])
def get_animals():
    """Fetch all animals or filtered animals based on query parameters"""
    try:
        filter_type = request.args.get("filter", "Reset")

        if USE_MOCK_DATA:
            filtered_animals = filter_mock_data(filter_type)
            return jsonify({"success": True, "data": filtered_animals}), 200

        
        # Use PostgreSQL
        conn = get_db()
        cur = conn.cursor(cursor_factory=RealDictCursor)
        
        query, params = build_postgres_query(filter_type)
        cur.execute(query, params)
        animals = cur.fetchall()
        
        cur.close()
        conn.close()
        
        return jsonify({"success": True, "data": animals}), 200

    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/animals/stats/breeds", methods=["GET"])
def get_breed_stats():
    try:
        # Get filter type from query parameters
        filter_type = request.args.get("filter", "Reset")

        if USE_MOCK_DATA:
            filtered_animals = filter_mock_data(filter_type)
            # Count breeds
            breed_counts = {}
            for animal in filtered_animals:
                breed = animal.get("breed", "Unknown")
                breed_counts[breed] = breed_counts.get(breed, 0) + 1

            # Convert to stats format
            stats = [
                {"_id": breed, "count": count} for breed, count in breed_counts.items()
            ]
            # Sort by count descending
            stats.sort(key=lambda x: x["count"], reverse=True)

            return jsonify({"success": True, "data": stats}), 200

        # Use PostgreSQL
        conn = get_db()
        cur = conn.cursor(cursor_factory=RealDictCursor)
        
        base_query, params = build_postgres_query(filter_type)
        
        stats_query = f"""
            WITH filtered_animals AS ({base_query})
            SELECT breed AS "_id", COUNT(*) as count
            FROM filtered_animals
            GROUP BY breed
            ORDER BY count DESC
        """
        
        cur.execute(stats_query, params)
        stats = cur.fetchall()
        
        cur.close()
        conn.close()

        return jsonify({"success": True, "data": stats}), 200
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/animals/nearest", methods=["POST"])
def get_nearest_animals():
    try:
        data = request.get_json()

        # required fields
        if not data or "latitude" not in data or "longitude" not in data:
            return (
                jsonify(
                    {
                        "success": False,
                        "error": "Missing latitude and/or longitude in request body",
                    }
                ),
                400,
            )

        incident_lat = float(data["latitude"])
        incident_lon = float(data["longitude"])
        filter_type = data.get("filter", "Reset")
        limit = int(data.get("limit", 5))

        if USE_MOCK_DATA:
            # Get filtered animals
            filtered_animals = filter_mock_data(filter_type)

            # Calculate distance for each animal
            animals_with_distance = []
            for animal in filtered_animals:
                distance = calculate_distance(
                    incident_lat,
                    incident_lon,
                    animal["location_lat"],
                    animal["location_long"],
                )
                animal_copy = animal.copy()
                animal_copy["distance_km"] = round(distance, 2)
                animals_with_distance.append(animal_copy)

            # Sort by distance and limit results
            sorted_animals = sorted(
                animals_with_distance, key=lambda x: x["distance_km"]
            )
            nearest_animals = sorted_animals[:limit]

            return (
                jsonify(
                    {
                        "success": True,
                        "incident_location": {
                            "latitude": incident_lat,
                            "longitude": incident_lon,
                        },
                        "data": nearest_animals,
                    }
                ),
                200,
            )
        
        # Use PostgreSQL with distance calculation
        conn = get_db()
        cur = conn.cursor(cursor_factory=RealDictCursor)
        
        base_query, params = build_postgres_query(filter_type)
        
        nearest_query = f"""
            WITH filtered_animals AS ({base_query})
            SELECT *,
                ROUND(
                    CAST(
                        6371 * 2 * ASIN(SQRT(
                            POWER(SIN(RADIANS((CAST(location_lat AS FLOAT) - %s) / 2)), 2) +
                            COS(RADIANS(%s)) * COS(RADIANS(CAST(location_lat AS FLOAT))) *
                            POWER(SIN(RADIANS((CAST(location_long AS FLOAT) - %s) / 2)), 2)
                        ))
                    AS NUMERIC), 2
                ) AS distance_km
            FROM filtered_animals
            WHERE location_lat IS NOT NULL AND location_long IS NOT NULL
            ORDER BY distance_km
            LIMIT %s
        """
        
        params.extend([incident_lat, incident_lat, incident_lon, limit])
        cur.execute(nearest_query, params)
        nearest_animals = cur.fetchall()
        
        cur.close()
        conn.close()
        
        return (
            jsonify(
                {
                    "success": True,
                    "incident_location": {
                        "latitude": incident_lat,
                        "longitude": incident_lon,
                    },
                    "data": nearest_animals,
                }
            ),
            200,
        )
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
