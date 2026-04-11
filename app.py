from flask import Flask , jsonify, request
import requests

app = Flask(__name__)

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

if __name__ == "__main__":
    app.run(debug=True, port=5050)
