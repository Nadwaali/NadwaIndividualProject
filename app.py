from flask import Flask , jsonify, request
from flask_cors import CORS
import requests


app = Flask(__name__)
CORS(app)

TWFY_API_KEY = "ECA8kKCuPjahBucokVDZHbKY"


@app.route("/hello")
def hello():
    return "Hello, Flask is working!"


@app.route("/lookup")
def lookup():
    postcode = request.args.get("postcode")

    if not postcode:
        return jsonify({"error": "Please provide a postcode"}), 400

    url = f"https://api.postcodes.io/postcodes/{postcode}"
    response = requests.get(url)

    if response.status_code != 200:
        return jsonify({"error": "Postcode lookup failed"}), 500

    data = response.json()

    return jsonify({
        "postcode": data["result"]["postcode"],
        "constituency": data["result"]["parliamentary_constituency"],
        "region": data["result"]["region"]
    })
@app.route("/mp")
def mp_lookup():
    postcode = request.args.get("postcode")

    if not postcode:
        return jsonify({"error": "Please provide a postcode"}), 400

    postcode_url = f"https://api.postcodes.io/postcodes/{postcode}"
    postcode_response = requests.get(postcode_url, timeout=10)

    if postcode_response.status_code != 200:
        return jsonify({"error": "Postcode lookup failed"}), 500

    postcode_data = postcode_response.json()

    if not postcode_data.get("result"):
        return jsonify({"error": "Invalid postcode"}), 404

    constituency = postcode_data["result"]["parliamentary_constituency"]

    twfy_url = "https://www.theyworkforyou.com/api/getMP"
    twfy_params = {
        "key": TWFY_API_KEY,
        "constituency": constituency,
        "output": "js"
    }

    twfy_response = requests.get(twfy_url, params=twfy_params, timeout=10)

    if twfy_response.status_code != 200:
        return jsonify({
            "error": "TheyWorkForYou API request failed",
            "details": twfy_response.text
        }), 502

    mp_data = twfy_response.json()

    if not mp_data:
        return jsonify({"error": "No MP found for this constituency"}), 404

    return jsonify({
        "postcode": postcode_data["result"]["postcode"],
        "constituency": constituency,
        "region": postcode_data["result"]["region"],
        "mp_name": mp_data.get("full_name"),
        "party": mp_data.get("party"),
        "person_id": mp_data.get("person_id"),
        "member_id": mp_data.get("member_id")
    })

if __name__ == "__main__":
    app.run(debug=True, port=5050)
