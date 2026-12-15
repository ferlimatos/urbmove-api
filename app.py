from flask import Flask, jsonify
from flask_cors import CORS
from auth.autenticacao import auth_bp
from corridas.corridas import corridas_bp

app = Flask(__name__)

CORS(app)

app.register_blueprint(auth_bp)
app.register_blueprint(corridas_bp)

@app.route("/health", methods=["GET"])
def check_health():
    return jsonify ({'mensagem':'API Mobilidade urbana funcionando!'}), 200
 
if __name__ == "__main__":
    app.run(debug=True, port=5000)