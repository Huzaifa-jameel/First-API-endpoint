from flask import Flask, jsonify, request

app = Flask(__name__)

# Endpoint 1: The root route returning a welcome JSON message
@app.route('/', methods=['GET'])
def home():
    return jsonify({"message": "Welcome to the smallest Python backend possible!"})

# Endpoint 2: A status route returning server health info
@app.route('/status', methods=['GET'])
def status():
    return jsonify({"status": "healthy", "version": "1.0.0"})

if __name__ == '__main__':
    app.run(port=5000)