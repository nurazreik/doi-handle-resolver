import os
from flask import Flask, render_template, request
import requests
import json

API_BASE = os.getenv("API_BASE_URL", "http://127.0.0.1:5000")
app = Flask(__name__)

def pretty(obj):
    """
    Formats a dictionary or object into a pretty-printed JSON string.
    
    Args:
        obj: The object to be formatted.
        
    Returns:
        str: Pretty-printed JSON string.
    """
    return json.dumps(obj, indent=2, ensure_ascii=False)

@app.route("/", methods=["GET"])
def index():
    """
    Renders the main index page.
    
    Returns:
        str: Rendered HTML template.
    """
    return render_template("index.html")

@app.route("/parse-site", methods=["POST"])
def parse_site():
    """
    Handles form submission for parsing an HS_SITE hex string.
    Communicates with the backend API to parse the string.
    
    Returns:
        str: Rendered HTML template with results or an error message.
    """
    hs_site = (request.form.get("hs_site") or "").strip()
    hs_site = "".join(hs_site.split())

    if not hs_site:
        return render_template("index.html", error_site="Please enter an HS_SITE hex string.")

    try:
        r = requests.post(f"{API_BASE}/siteinfostring", json={"hs_site": hs_site}, timeout=10)
        data = r.json()
    except Exception as e:
        return render_template("index.html", error_site=f"UI error: {e}")

    if r.status_code != 200:
        return render_template("index.html", error_site=data.get("error", "Request failed"), hs_site_value=hs_site)

    return render_template("index.html", result_site=pretty(data), hs_site_value=hs_site)

@app.route("/resolve-prefix", methods=["POST"])
def resolve_prefix():
    """
    Handles form submission for resolving a DOI prefix.
    Communicates with the backend API to perform the resolution.
    
    Returns:
        str: Rendered HTML template with results or an error message.
    """
    prefix = (request.form.get("prefix") or "").strip()

    if not prefix:
        return render_template("index.html", error_prefix="Please enter a prefix (e.g., 21.11125).")

    try:
        r = requests.get(f"{API_BASE}/{prefix}", timeout=10)
        data = r.json()
    except Exception as e:
        return render_template("index.html", error_prefix=f"UI error: {e}")

    if r.status_code != 200:
        return render_template("index.html", error_prefix=data.get("error", "Request failed"), prefix_value=prefix)

    return render_template("index.html", result_prefix=pretty(data), prefix_value=prefix)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001, debug=os.getenv("FLASK_DEBUG", "false").lower() == "true")
