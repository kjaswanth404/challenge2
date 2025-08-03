from flask import Flask, request, jsonify, redirect, url_for
import string
import secrets
from datetime import datetime, timezone
from urllib.parse import urlparse

app = Flask(__name__)

url_data = {}

def generate_short_code(length=6):
    """
    Generates a unique, alphanumeric short code of a given length.
    Ensures the generated code does not already exist in the url_data store.
    """
    characters = string.ascii_letters + string.digits
    while True:
        short_code = ''.join(secrets.choice(characters) for _ in range(length))
        if short_code not in url_data:
            return short_code

def validate_url(url):
    """
    Validates a URL to ensure it has a scheme (e.g., http, https) and a network location.
    """
    try:
        result = urlparse(url)
        return all([result.scheme, result.netloc])
    except ValueError:
        return False

# Health check endpoint
@app.route('/')
def home():
    """
    A simple health check endpoint that returns a JSON response.
    """
    return jsonify({
        "status": "healthy",
        "service": "URL Shortener API"
    })

# Shorten URL Endpoint
@app.route('/api/shorten', methods=['POST'])
def shorten_url():
    """
    Accepts a long URL, validates it, generates a unique short code,
    and stores the mapping with a click count and timestamp.
    Returns a JSON object with the new short code and the full short URL.
    """
    data = request.get_json()
    long_url = data.get('url')

    if not long_url or not validate_url(long_url):
        return jsonify({"error": "Invalid URL provided"}), 400

    short_code = generate_short_code()
    
    url_data[short_code] = {
        'long_url': long_url,
        'clicks': 0,
        'created_at': datetime.now(timezone.utc).isoformat()
    }

    # Construct the full short URL using the host and the short code
    short_url = request.host_url + short_code
    
    return jsonify({
        "short_code": short_code, 
        "short_url": short_url
    }), 201

@app.route('/<short_code>')
def redirect_to_url(short_code):
    """
    Redirects the user from the short code URL to the original long URL.
    Increments the click count for the short code.
    Returns a 404 error if the short code is not found.
    """
    if short_code in url_data:
        long_url = url_data[short_code]['long_url']
        url_data[short_code]['clicks'] += 1
        return redirect(long_url)
    else:
        return jsonify({"error": "Short code not found"}), 404

@app.route('/api/stats/<short_code>', methods=['GET'])
def get_stats(short_code):
    """
    Returns analytics for a given short code, including the original URL,
    the number of clicks, and the creation timestamp.
    Returns a 404 error if the short code is not found.
    """
    if short_code in url_data:
        data = url_data[short_code]
        return jsonify({
            "url": data['long_url'],
            "clicks": data['clicks'],
            "created_at": data['created_at']
        }), 200
    else:
        return jsonify({"error": "Short code not found"}), 404

if __name__ == '__main__':
    app.run(debug=True)