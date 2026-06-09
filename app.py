from flask import Flask
import threading
from dns_server import setup_dns
from routes import bp
import config
import os
import uuid

# Create a random /UUID path each time you start the server
UI_PATH = uuid.uuid4().hex

# Create the flask webapp
def create_app():
    app = Flask(__name__)
    # Ensure storage folder exists
    os.makedirs(os.path.dirname(config.LOG_FILE), exist_ok=True)
    # Add the random UUID path to the config
    app.config["UI_PATH"] = UI_PATH
    app.register_blueprint(bp)
    return app

# Start the flask webapp
def run_flask():
    app = create_app()
    app.run(host="0.0.0.0", port=8000, debug=True, use_reloader=False)

if __name__ == "__main__":
    
    # ✅ Start flask in a second thread
    flask_thread = threading.Thread(target=run_flask, daemon=True)
    flask_thread.start()
    print(f"🌐 UI available on : http://127.0.0.1:8000/{UI_PATH}")
    # ✅ DNS (Twisted) run on the main thread
    setup_dns()
