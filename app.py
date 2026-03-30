from flask import Flask, render_template, request, jsonify, send_file
import json, os, datetime, random, math
from pathlib import Path

app = Flask(__name__)
DATA_FILE = Path("data/patient_data.json")

def load_data():
    if DATA_FILE.exists():
        with open(DATA_FILE) as f:
            return json.load(f)
    return {
        "profile": None,
        "crises": [],
        "medications": [],
        "vitals": [],
        "triggers": {}
    }

def save_data(data):
    DATA_FILE.parent.mkdir(exist_ok=True)
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2, default=str)

@app.route("/")
def index():
    data = load_data()
    return render_template("index.html", has_profile=data["profile"] is not None)

@app.route("/api/save_profile", methods=["POST"])
def save_profile():
    data = load_data()
    data["profile"] = request.json
    data["profile"]["created_at"] = str(datetime.datetime.now())
    save_data(data)
    return jsonify({"ok": True})

@app.route("/api/get_profile")
def get_profile():
    data = load_data()
    return jsonify(data["profile"] or {})

@app.route("/api/log_crisis", methods=["POST"])
def log_crisis():
    data = load_data()
    crisis = request.json
    crisis["id"] = len(data["crises"]) + 1
    crisis["timestamp"] = str(datetime.datetime.now())
    data["crises"].append(crisis)
    save_data(data)
    return jsonify({"ok": True, "id": crisis["id"]})

@app.route("/api/get_crises")
def get_crises():
    data = load_data()
    return jsonify(data["crises"])

@app.route("/api/log_vitals", methods=["POST"])
def log_vitals():
    data = load_data()
    vitals = request.json
    vitals["timestamp"] = str(datetime.datetime.now())
    data["vitals"].append(vitals)
    if len(data["vitals"]) > 200:
        data["vitals"] = data["vitals"][-200:]
    save_data(data)
    return jsonify({"ok": True})

@app.route("/api/get_vitals")
def get_vitals():
    data = load_data()
    return jsonify(data["vitals"][-50:])

@app.route("/api/risk_prediction")
def risk_prediction():
    data = load_data()
    crises = data["crises"]
    vitals = data["vitals"]
    
    risk = 25
    factors = []
    
    if crises:
        recent = [c for c in crises if c.get("timestamp")]
        if len(recent) >= 3:
            risk += 20
            factors.append("Alta frequência recente de crises")
        
        # Check recent triggers
        recent_triggers = []
        for c in crises[-5:]:
            recent_triggers.extend(c.get("triggers", []))
        
        if "estresse" in recent_triggers:
            risk += 15
            factors.append("Estresse relatado recentemente")
        if "álcool" in recent_triggers or "alcool" in recent_triggers:
            risk += 20
            factors.append("Consumo de álcool recente")
        if "privação de sono" in recent_triggers or "sono" in recent_triggers:
            risk += 15
            factors.append("Privação de sono")
        if "luz forte" in recent_triggers or "sol" in recent_triggers:
            risk += 10
            factors.append("Exposição à luz intensa")
    
    if vitals:
        last = vitals[-1]
        bpm = last.get("bpm", 72)
        if bpm > 100:
            risk += 15
            factors.append(f"BPM elevado ({bpm})")
        elif bpm > 90:
            risk += 8
    
    # Seasonal factor (cluster headaches are seasonal)
    month = datetime.datetime.now().month
    if month in [3, 4, 9, 10]:  # Spring/Fall - higher risk
        risk += 10
        factors.append("Período sazonal de maior risco")
    
    risk = min(risk, 98)
    
    level = "BAIXO" if risk < 40 else "MODERADO" if risk < 65 else "ALTO" if risk < 80 else "CRÍTICO"
    
    return jsonify({
        "risk": risk,
        "level": level,
        "factors": factors,
        "next_window": "próximas 12h",
        "recommendation": get_recommendation(risk)
    })

def get_recommendation(risk):
    if risk < 40:
        return "Continue monitoramento regular. Mantenha rotina de sono e evite gatilhos conhecidos."
    elif risk < 65:
        return "Risco moderado detectado. Evite álcool, reduza estresse e tenha medicação de resgate disponível."
    elif risk < 80:
        return "ATENÇÃO: Alta probabilidade de crise. Prepare oxigênio, evite gatilhos, descanse em ambiente escuro."
    else:
        return "ALERTA CRÍTICO: Crise iminente provável. Ative protocolo de prevenção imediatamente."

@app.route("/api/ai_chat", methods=["POST"])
def ai_chat():
    """Simulated AI pre-consultation - in production connect to real LLM API"""
    msg = request.json.get("message", "").lower()
    data = load_data()
    profile = data.get("profile") or {}
    
    responses = {
        "dor": "Entendo que você está com dor. Na cefaleia em salvas, a dor tipicamente é unilateral, intensa (8-10/10), na região orbital/temporal. Você pode descrever onde exatamente sente? Use o mapa anatômico para marcar.",
        "crise": "Uma crise de cefaleia em salvas dura entre 15-180 minutos. Se estiver em crise agora: 1) Ative o Modo SOS, 2) Inicie o oxigênio (12-15 L/min por 15 min), 3) Se prescrito, use triptano nasal ou injeção.",
        "oxigênio": "O oxigênio de alto fluxo (12-15 L/min por 15-20 min com máscara não-rebreather) é o tratamento de primeira linha para crise aguda de cefaleia em salvas, com eficácia de até 70-80%.",
        "gatilho": "Os principais gatilhos da cefaleia em salvas são: álcool (principal), nitroglicerina, histamina, calor excessivo, privação de sono, estresse intenso, altitude e luzes intensas.",
        "remédio": "Os medicamentos para cefaleia em salvas incluem: AGUDOS (sumatriptano injetável, oxigênio) e PREVENTIVOS (verapamil, lítio, corticoides no início do período). Sempre siga a prescrição médica.",
        "infarto": "⚠️ IMPORTANTE: Sumatriptano e ergotamínicos são contraindicados em doenças cardiovasculares. Se você tem risco cardíaco, informe seu médico. Sinais de alerta: dor no peito, braço esquerdo, suor frio - ligue 192 imediatamente.",
        "default": "Sou o assistente de pré-atendimento ClusterGuard AI. Posso ajudar com informações sobre cefaleia em salvas, orientação durante crises, análise de gatilhos e preparação para consulta médica. Como posso ajudar?"
    }
    
    response = responses["default"]
    for key in responses:
        if key in msg:
            response = responses[key]
            break
    
    # Add patient context
    name = profile.get("name", "")
    if name:
        response = f"**{name}**, " + response[0].lower() + response[1:]
    
    return jsonify({"response": response, "timestamp": str(datetime.datetime.now())})

@app.route("/api/generate_report")
def generate_report():
    data = load_data()
    profile = data.get("profile") or {}
    crises = data.get("crises", [])
    vitals = data.get("vitals", [])
    
    # Calculate stats
    total_crises = len(crises)
    avg_pain = sum(c.get("pain_level", 0) for c in crises) / max(total_crises, 1)
    
    trigger_counts = {}
    for c in crises:
        for t in c.get("triggers", []):
            trigger_counts[t] = trigger_counts.get(t, 0) + 1
    
    top_triggers = sorted(trigger_counts.items(), key=lambda x: -x[1])[:5]
    
    avg_bpm = sum(v.get("bpm", 0) for v in vitals) / max(len(vitals), 1) if vitals else 0
    
    report = {
        "patient": profile,
        "generated_at": str(datetime.datetime.now()),
        "summary": {
            "total_crises": total_crises,
            "avg_pain_level": round(avg_pain, 1),
            "top_triggers": top_triggers,
            "avg_bpm": round(avg_bpm, 1),
            "monitoring_days": (datetime.datetime.now() - datetime.datetime.fromisoformat(
                profile.get("created_at", str(datetime.datetime.now()))[:19]
            )).days if profile.get("created_at") else 0
        },
        "crises": crises,
        "vitals_summary": vitals[-20:] if vitals else []
    }
    
    return jsonify(report)

@app.route("/api/infarct_risk", methods=["POST"])
def infarct_risk():
    meds = request.json.get("medications", [])
    bpm = request.json.get("bpm", 72)
    
    warnings = []
    risk_level = "NORMAL"
    
    high_risk_combos = ["sumatriptano", "ergotamina", "triptano"]
    cardiac_risk_meds = ["sumatriptano", "ergotamina", "frovatriptano", "rizatriptano"]
    
    med_names = [m.lower() for m in meds]
    
    if any(m in " ".join(med_names) for m in cardiac_risk_meds):
        if bpm > 110:
            warnings.append("⚠️ ALERTA: BPM elevado + triptano = risco cardiovascular aumentado. Consulte médico.")
            risk_level = "ALTO"
        
        count_triptanos = sum(1 for m in med_names if any(t in m for t in high_risk_combos))
        if count_triptanos > 1:
            warnings.append("⚠️ ATENÇÃO: Combinação de múltiplos triptanos detectada. Risco de vasoconstrição grave.")
            risk_level = "CRÍTICO"
    
    if bpm > 120:
        warnings.append("⚠️ BPM crítico (>120). Repouso imediato. Se persistir, procure emergência.")
        risk_level = "CRÍTICO"
    
    if not warnings:
        warnings.append("✅ Sem alertas críticos detectados no momento.")
    
    return jsonify({"warnings": warnings, "risk_level": risk_level})
if __name__ == "__main__":
    print("🧠 ClusterGuard AI iniciando...")
    print("📱 Acesse: http://localhost:5000")
    app.run(debug=True, port=5000, host='0.0.0.0')