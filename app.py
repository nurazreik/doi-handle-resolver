import os
import logging
import base64

import requests
from flask import Flask, request, jsonify
from handle_parser import parse_hs_site

app = Flask(__name__)

# Task 2
@app.route("/siteinfostring", methods=["POST"])
def site_info_string():
    """
    Endpoint to parse an HS_SITE hex string into a JSON response.
    
    Returns:
        tuple: A JSON response with the parsed HS_SITE data or an error message,
               along with the corresponding HTTP status code.
    """
    if not request.is_json:
        return jsonify({"error": "Request must be JSON with field 'hs_site' (HS_SITE hex string)."}), 400

    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Request JSON must be an object with field 'hs_site'."}), 400

    hs_site_data_string = str(data.get("hs_site", "")).strip()
    if not hs_site_data_string:
        return jsonify({"error": "Missing HS_SITE data string (JSON field 'hs_site')."}), 400

    hs_site_data_string = "".join(hs_site_data_string.split())

    try:
        result = parse_hs_site(hs_site_data_string)
    except Exception as e:
        logging.warning("Failed to parse HS_SITE: %s", e)
        return jsonify({"error": "Invalid HS_SITE data string."}), 400

    return jsonify(result), 200


# Task 3 + 4
@app.route("/<prefix>", methods=["GET"])
def prefix_info(prefix):
    """
    Endpoint to resolve a DOI prefix, recursively following HS_SERV redirects
    until an HS_SITE is found or a loop/limit is reached.
    
    Args:
        prefix (str): The DOI prefix to resolve.
        
    Returns:
        tuple: A JSON response containing the resolved HS_SITE results and routing info,
               along with the corresponding HTTP status code.
    """
    visited = set()
    number_of_hops = 0
    current_prefix = prefix
    visited.add(current_prefix)

    while True:
        handle_url = f"https://hdl.handle.net/api/handles/{current_prefix}"
        r = requests.get(handle_url, timeout=10)

        if r.status_code != 200:
            return jsonify({"error": f"Prefix {current_prefix} not found"}), 404

        data = r.json()
        results = []

        for entry in data.get("values", []):
            if entry.get("type") not in ("HS_SITE", "DISABLED__HS_SITE"):
                continue

            raw_value = entry.get("data", {}).get("value")
            if not isinstance(raw_value, str) or not raw_value.strip():
                continue

            try:
                hs_site_hex = base64.b64decode(raw_value).hex()
                results.append(parse_hs_site(hs_site_hex))
            except Exception:
                continue

        if results:
            resp = {"results": results}
            resp["prefix"] = current_prefix
            resp["hs_serv"] = {"followed": number_of_hops > 0, "hops": number_of_hops}

            return jsonify(resp), 200

        next_prefix, number_of_hops = prefix_resolve(handle_url, data, visited, number_of_hops)

        if isinstance(next_prefix, dict):
            next_prefix["hs_serv"] = {"followed": number_of_hops > 0, "hops": number_of_hops}
            return jsonify(next_prefix), 400

        
        if number_of_hops > 20:
            return jsonify({
                "error": "too many hops",
                "hs_serv": {"followed": number_of_hops > 0, "hops": number_of_hops}
                }), 508

        current_prefix = next_prefix


# Task 4
def prefix_resolve(handle_url, data, visited, number_of_hops):
    """
    Helper function to process HS_SERV entries and determine the next prefix.
    It tracks visited prefixes to detect loops.
    
    Args:
        handle_url (str): The URL of the current handle.
        data (dict): The JSON data from the handle API.
        visited (set): A set of previously visited prefixes.
        number_of_hops (int): The current number of hops taken.
        
    Returns:
        tuple: A tuple containing the next prefix (str) or error dict,
               and the updated number of hops (int).
    """
    values = data.get("values", [])

    for entry in values:
        if entry.get("type") in ("HS_SERV", "DISABLED__HS_SERV"):
            temp = str(entry.get("data", {}).get("value", "")).strip()
            if not temp:
                continue

            next_prefix = temp.split("/")[-1].strip()

            if next_prefix in visited:
                return {"error": "loop"}, number_of_hops

            visited.add(next_prefix)
            number_of_hops += 1

            return next_prefix, number_of_hops

    return {"error": "No HS_SITE entries found"}, number_of_hops



if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=os.getenv("FLASK_DEBUG", "false").lower() == "true")
