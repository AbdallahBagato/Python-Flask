from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import os
 
app = Flask(__name__)
 
# ── Environment-variable config ──────────────────────────────────────────────
DB_PATH = os.environ.get("DATABASE_URL", "sqlite:///data/records.db")
app.config["SQLALCHEMY_DATABASE_URI"] = DB_PATH
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-secret-change-me")
 
db = SQLAlchemy(app)
 
 
# ── Model ────────────────────────────────────────────────────────────────────
class Record(db.Model):
    __tablename__ = "records"
 
    id         = db.Column(db.Integer, primary_key=True)
    name       = db.Column(db.String(120), nullable=False)
    value      = db.Column(db.Text,        nullable=True)
    created_at = db.Column(db.DateTime,    default=datetime.utcnow)
    updated_at = db.Column(db.DateTime,    default=datetime.utcnow, onupdate=datetime.utcnow)
 
    def to_dict(self):
        return {
            "id":         self.id,
            "name":       self.name,
            "value":      self.value,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }
 
 
# ── Bootstrap DB ─────────────────────────────────────────────────────────────
with app.app_context():
    os.makedirs("data", exist_ok=True)
    db.create_all()
 
 
# ── Routes ───────────────────────────────────────────────────────────────────
@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "db": DB_PATH}), 200
 
 
@app.route("/records", methods=["GET"])
def list_records():
    records = Record.query.order_by(Record.created_at.desc()).all()
    return jsonify([r.to_dict() for r in records]), 200
 
 
@app.route("/records/<int:record_id>", methods=["GET"])
def get_record(record_id):
    record = Record.query.get_or_404(record_id)
    return jsonify(record.to_dict()), 200
 
 
@app.route("/records", methods=["POST"])
def create_record():
    data = request.get_json(force=True)
    if not data or "name" not in data:
        return jsonify({"error": "'name' field is required"}), 400
 
    record = Record(name=data["name"], value=data.get("value"))
    db.session.add(record)
    db.session.commit()
    return jsonify(record.to_dict()), 201
 
 
@app.route("/records/<int:record_id>", methods=["PUT"])
def update_record(record_id):
    record = Record.query.get_or_404(record_id)
    data = request.get_json(force=True)
 
    if "name"  in data: record.name  = data["name"]
    if "value" in data: record.value = data["value"]
    record.updated_at = datetime.utcnow()
 
    db.session.commit()
    return jsonify(record.to_dict()), 200
 
 
@app.route("/records/<int:record_id>", methods=["DELETE"])
def delete_record(record_id):
    record = Record.query.get_or_404(record_id)
    db.session.delete(record)
    db.session.commit()
    return jsonify({"message": f"Record {record_id} deleted"}), 200
 
 
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("FLASK_DEBUG", "false").lower() == "true"
    app.run(host="0.0.0.0", port=port, debug=debug)
