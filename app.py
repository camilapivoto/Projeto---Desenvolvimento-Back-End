from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from marshmallow_sqlalchemy import SQLAlchemySchema, auto_field
from marshmallow import fields, ValidationError
from datetime import datetime

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "postgresql+pg8000://postgres:1234@localhost:5432/sghss_db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)

# MODELOS
class Paciente(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    data_nascimento = db.Column(db.Date, nullable=False)
    telefone = db.Column(db.String(20))
    email = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Medico(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    especialidade = db.Column(db.String(100), nullable=False)
    telefone = db.Column(db.String(20))
    email = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Consulta(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    paciente_id = db.Column(db.Integer, db.ForeignKey('paciente.id'), nullable=False)
    medico_id = db.Column(db.Integer, db.ForeignKey('medico.id'), nullable=False)
    data = db.Column(db.DateTime, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

# SCHEMAS
class PacienteSchema(SQLAlchemySchema):
    class Meta:
        model = Paciente
        load_instance = True

    id = auto_field(dump_only=True)
    nome = auto_field(required=True)
    data_nascimento = auto_field(required=True)
    telefone = auto_field()
    email = auto_field()
    created_at = auto_field(dump_only=True)

class MedicoSchema(SQLAlchemySchema):
    class Meta:
        model = Medico
        load_instance = True

    id = auto_field(dump_only=True)
    nome = auto_field(required=True)
    especialidade = auto_field(required=True)
    telefone = auto_field()
    email = auto_field()
    created_at = auto_field(dump_only=True)

class ConsultaSchema(SQLAlchemySchema):
    class Meta:
        model = Consulta
        load_instance = True

    id = auto_field(dump_only=True)
    paciente_id = auto_field(required=True)
    medico_id = auto_field(required=True)
    data = auto_field(required=True)
    created_at = auto_field(dump_only=True)

paciente_schema = PacienteSchema()
medico_schema = MedicoSchema()
consulta_schema = ConsultaSchema()

# ROTAS PACIENTES
@app.route("/pacientes", methods=["POST"])
def create_paciente():
    data = request.get_json()
    try:
        obj = paciente_schema.load(data, session=db.session)
        db.session.add(obj)
        db.session.commit()
        return paciente_schema.dump(obj), 201
    except ValidationError as err:
        return {"error": "validation_error", "messages": err.messages}, 400

@app.route("/pacientes", methods=["GET"])
def list_pacientes():
    pacientes = Paciente.query.all()
    return {
        "items": [paciente_schema.dump(p) for p in pacientes],
        "page": 1,
        "per_page": 10,
        "total": len(pacientes)
    }

# ROTAS MÉDICOS
@app.route("/medicos", methods=["POST"])
def create_medico():
    data = request.get_json()
    try:
        obj = medico_schema.load(data, session=db.session)
        db.session.add(obj)
        db.session.commit()
        return medico_schema.dump(obj), 201
    except ValidationError as err:
        return {"error": "validation_error", "messages": err.messages}, 400

@app.route("/medicos", methods=["GET"])
def list_medicos():
    medicos = Medico.query.all()
    return {
        "items": [medico_schema.dump(m) for m in medicos],
        "page": 1,
        "per_page": 10,
        "total": len(medicos)
    }

# ROTAS CONSULTAS
@app.route("/consultas", methods=["POST"])
def create_consulta():
    data = request.get_json()
    try:
        obj = consulta_schema.load(data, session=db.session)
        db.session.add(obj)
        db.session.commit()
        return consulta_schema.dump(obj), 201
    except ValidationError as err:
        return {"error": "validation_error", "messages": err.messages}, 400

@app.route("/consultas", methods=["GET"])
def list_consultas():
    consultas = Consulta.query.all()
    return {
        "items": [consulta_schema.dump(c) for c in consultas],
        "page": 1,
        "per_page": 10,
        "total": len(consultas)
    }

# INICIALIZAÇÃO
with app.app_context():
    db.create_all()

if __name__ == "__main__":
    app.run(debug=True)
