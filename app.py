import requests
from flask import Flask, request, jsonify
from Aufgabe1 import parse_hs_site
import base64

app = Flask(__name__)

# Aufgabe 2
@app.route("/siteinfostring", methods=["POST"])
def siteinfostring():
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
    except Exception:
        return jsonify({"error": "Invalid HS_SITE data string."}), 400

    return jsonify(result), 200


# Aufgabe 3 + 4
@app.route("/<prefix>", methods=["GET"])
def prefixInfo(prefix):
    visited = set()
    numberOf = 0
    currentPrefix = prefix
    visited.add(currentPrefix)

    while True:
        handleUrl = f"https://hdl.handle.net/api/handles/{currentPrefix}"
        r = requests.get(handleUrl)

        if r.status_code != 200:
            return jsonify({"error": f"Prefix {currentPrefix} not found"}), 404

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
            resp["prefix"] = currentPrefix
            resp["hs_serv"] = {"followed": numberOf > 0, "hops": numberOf}

            return jsonify(resp), 200

        nextPrefix, numberOf = prefixResolve(handleUrl, data, visited, numberOf)

        if isinstance(nextPrefix, dict):
            nextPrefix["hs_serv"] = {"followed": numberOf > 0, "hops": numberOf}
            return jsonify(nextPrefix), 400

        
        if numberOf > 20:
            return jsonify({
                "error": "too many hops",
                "hs_serv": {"followed": numberOf > 0, "hops": numberOf}
                }), 508

        currentPrefix = nextPrefix


# Aufgabe 4
def prefixResolve(handleUrl, data, visited, numberOf):
    values = data.get("values", [])

    for entry in values:
        if entry.get("type") in ("HS_SERV", "DISABLED__HS_SERV"):
            temp = str(entry.get("data", {}).get("value", "")).strip()
            if not temp:
                continue

            nextPrefix = temp.split("/")[-1].strip()

            if nextPrefix in visited:
                return {"error": "loop"}, numberOf

            visited.add(nextPrefix)
            numberOf += 1

            return nextPrefix, numberOf

    return {"error": "No HS_SITE entries found"}, numberOf



if __name__ == "__main__":
    app.run(debug=True)
