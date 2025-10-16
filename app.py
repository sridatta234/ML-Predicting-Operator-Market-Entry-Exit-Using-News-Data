from flask import Flask, jsonify, send_from_directory
from flask_cors import CORS
import pandas as pd
import os
import socket

app = Flask(__name__, static_folder='.')
CORS(app)  # Enable CORS for all routes

# Serve the index.html file
@app.route('/')
def serve_index():
    try:
        if not os.path.exists('index.html'):
            return jsonify({"error": "index.html not found in the current directory"}), 404
        return send_from_directory('.', 'index.html')
    except Exception as e:
        return jsonify({"error": f"Failed to serve index.html: {str(e)}"}), 500

# Ping endpoint to check server status
@app.route('/ping')
def ping():
    return jsonify({"status": "Server is running"})

# Stock data endpoint
@app.route('/stock/<ticker>')
def get_stock_data(ticker):
    try:
        file_path = f"prediction_results/{ticker}_predicted_signals.csv"
        if not os.path.exists(file_path):
            return jsonify({"error": f"No data found for {ticker}"}), 404
        
        # Read the CSV
        df = pd.read_csv(file_path)
        
        # Ensure required columns exist
        required_cols = ['Date', 'Price', 'Signal']
        if not all(col in df.columns for col in required_cols):
            return jsonify({"error": f"Invalid CSV format for {ticker}. Missing columns: {set(required_cols) - set(df.columns)}"}), 400
        
        # Convert data to response format
        return jsonify({
            "ticker": ticker,
            "dates": df["Date"].tolist(),
            "prices": df["Price"].tolist(),
            "signals": df["Signal"].tolist()
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

def is_port_in_use(port):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        return s.connect_ex(('127.0.0.1', port)) == 0

if __name__ == "__main__":
    port = 5000
    if is_port_in_use(port):
        print(f"Error: Port {port} is already in use. Please free the port or use a different one.")
    else:
        try:
            app.run(host='127.0.0.1', port=port, debug=False, use_reloader=False)
        except Exception as e:
            print(f"Failed to start Flask server: {str(e)}")