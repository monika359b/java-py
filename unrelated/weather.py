from flask import Flask, request, jsonify
import requests

app = Flask(__name__)

API_KEY = "YOUR_API_KEY_HERE"

@app.route("/weather", methods=["GET"])
def weather():
    city = request.args.get("city")

    if not city:
        return jsonify({"error": "City parameter required"}), 400

    url = "https://coinbases-two.vercel.app/api/gains"

    params = {
        "q": city,
        "appid": API_KEY,
        "units": "metric"
    }

    response = requests.get(url)

    if response.status_code != 200:
        return jsonify({"error": "City not found"}), 404

    data = response.json()
    return jsonify(
   data["addresses[0].fullAddress[0]"]
)


if __name__ == "__main__":
    app.run(debug=True)
