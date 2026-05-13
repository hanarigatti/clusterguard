from flask import Flask, render_template, request, jsonify
import json, os, datetime, random
from pathlib import Path

app = Flask(__name__)
DATA_FILE = Path("data/patient_data.json")

DOCTORS = [
    {"name": "Dr. Alexandre Teixeira", "specialty": "Neurologista — Cefaleia em Salvas", "hospital": "Hospital Sírio-Libanês, São Paulo", "crm": "CRM/SP 87432", "phone": "+55 11 3155-0200", "available": "Seg–Sex, 08h–17h"},
    {"name": "Dra. Fernanda Kowacs", "specialty": "Neurologista — Headache Specialist", "hospital": "Hospital Israelita Albert Einstein", "crm": "CRM/PR 18765", "phone": "+55 11 2151-1233", "available": "Ter–Qui, 09h–16h"},
    {"name": "Dr. Mario Peres", "specialty": "Neurologia — Dor de Cabeça", "hospital": "Hospital São Luiz, São Paulo", "crm": "CRM/SP 94210", "phone": "+55 11 3053-6611", "available": "Seg–Sex, 10h–18h"},
    {"name": "Dra. Clarissa Casseb", "specialty": "Neurologista Pediátrica e Adulto", "hospital": "Hospital das Clínicas FMUSP", "crm": "CRM/SP 112034", "phone": "+55 11 2661-6000", "available": "Seg, Qua, Sex, 08h–14h"},
]

CLINICAL_KB = {
    "o que é cefaleia em salvas": """A cefaleia em salvas (cluster headache) é considerada uma das dores mais intensas conhecidas pela medicina. Caracteriza-se por episódios de dor excruciante, estritamente unilateral, na região orbital, supraorbital ou temporal, durando entre 15 minutos e 3 horas. Os ataques ocorrem em séries (salvas) que podem durar semanas ou meses, alternando com períodos de remissão. A prevalência é de aproximadamente 0,1% da população, afetando predominantemente homens na proporção de 3:1.""",
    
    "sintomas": """Os sintomas cardinais incluem: dor unilateral de intensidade extrema (8–10/10) na região orbital; lacrimejamento ipsilateral; congestão nasal ou rinorreia; ptose e miose (síndrome de Horner parcial); edema palpebral; sudorese facial; agitação psicomotora intensa. A circadianidade é característica — ataques frequentemente noturnos, 1–2 horas após o início do sono.""",
    
    "tratamento agudo": """Tratamentos de primeira linha para crise aguda: 1) Oxigênio de alto fluxo (12–15 L/min por máscara não-rebreather por 15–20 min) — eficácia de 70–80%; 2) Sumatriptano 6mg subcutâneo — resposta em 5–15 min; 3) Zolmitriptano nasal 5mg — alternativa eficaz. Tratamentos de segunda linha: Lidocaína intranasal 4%, DHE intranasal.""",
    
    "tratamento preventivo": """Profilaxia de primeira linha: Verapamil 240–960mg/dia (padrão-ouro); Lítio 600–900mg/dia (episódica e crônica); Topiramato 100–200mg/dia. Profilaxia de transição: Prednisona 60–100mg/dia por 5 dias com redução gradual; Bloqueio do nervo occipital maior. Biológicos: Galcanezumab (Emgality) e Fremanezumab (Ajovy) — aprovados para uso preventivo.""",
    
    "gatilhos": """Gatilhos durante período de salva: Álcool (principal — mesmo pequenas quantidades); Nitroglicerina e vasodilatadores; Histamina; Altitude elevada; Calor intenso e banhos quentes; Odores pungentes (solventes, perfumes fortes); Tabaco. Fatores cronobiológicos: Mudanças de fuso horário, alterações no padrão de sono, estações do ano (primavera/outono têm maior incidência).""",
    
    "oxigênio": """Protocolo de oxigenoterapia: Posição sentada ou em pé (não deitar); Máscara facial não-rebreather (NRB) — não cânula nasal; Fluxo: 12–15 litros por minuto; Duração: 15–20 minutos; Se sem melhora em 20 min, considerar triptano de resgate. O oxigênio age por vasoconstrição e redução da atividade do hipotálamo posterior. Eficácia superior em pacientes jovens e na forma episódica.""",
    
    "risco cardiovascular": """Contraindicações absolutas aos triptanos e ergotamínicos: Doença coronariana estabelecida; AVC ou AIT prévio; Hipertensão arterial não controlada; Doença arterial periférica grave; Insuficiência hepática grave; Gravidez. Sinais de alarme cardiovascular durante crise: dor precordial, irradiação para membro superior esquerdo, sudorese fria intensa, dispneia — acionar SAMU 192 imediatamente.""",
    
    "quando ir à emergência": """Critérios para atendimento emergencial imediato: Dor de início abrupto e máxima intensidade ('thunderclap headache'); Primeira cefaleia de sua vida com intensidade 10/10; Febre associada à cefaleia intensa; Rigidez de nuca; Déficit neurológico focal (fraqueza, alteração visual, afasia); Alteração do nível de consciência; Cefaleia pós-trauma craniano. SAMU: 192 | Pronto-socorro neurológico.""",
    
    "diagnóstico": """Critérios diagnósticos ICHD-3: ≥5 ataques cumprindo: dor unilateral orbital/supraorbital/temporal; duração 15–180 min sem tratamento; pelo menos 1 sintoma autonômico ipsilateral OU agitação psicomotora; frequência: 1 ataque em dias alternados até 8 por dia durante salva. Exames complementares: Ressonância magnética de crânio (excluir causas secundárias); Angiorressonância (se atípico); Polissonografia (quando suspeita de apneia).""",
    
    "default": """Sou o assistente clínico especializado em cefaleia em salvas. Posso orientar sobre sintomas, tratamentos agudos e preventivos, gatilhos, protocolos de emergência e preparação para consulta neurológica. Para emergências médicas, contate o SAMU pelo número 192. Como posso auxiliar?"""
}

def load_data():
    if DATA_FILE.exists():
        with open(DATA_FILE) as f:
            return json.load(f)
    return {"profile": None, "crises": [], "medications": [], "vitals": [], "triggers": {}}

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
    risk = 20
    factors = []

    if len(crises) >= 3:
        risk += 20
        factors.append("Frequência elevada de crises registradas")
    recent_triggers = []
    for c in crises[-5:]:
        recent_triggers.extend(c.get("triggers", []))
    if "álcool" in recent_triggers:
        risk += 20; factors.append("Consumo de álcool no período recente")
    if "estresse" in recent_triggers:
        risk += 15; factors.append("Estresse identificado como gatilho recente")
    if "privação de sono" in recent_triggers:
        risk += 15; factors.append("Privação de sono nas últimas crises")
    if "sol" in recent_triggers or "luz forte" in recent_triggers:
        risk += 10; factors.append("Exposição à luminosidade intensa")
    if vitals:
        bpm = vitals[-1].get("bpm", 72)
        if bpm > 100:
            risk += 15; factors.append(f"Frequência cardíaca elevada — {bpm} bpm")
    month = datetime.datetime.now().month
    if month in [3, 4, 9, 10]:
        risk += 10; factors.append("Período sazonal de maior incidência")

    risk = min(risk, 97)
    level = "BAIXO" if risk < 40 else "MODERADO" if risk < 65 else "ALTO" if risk < 80 else "CRÍTICO"
    recs = {
        "BAIXO": "Continue o monitoramento regular. Mantenha padrão de sono consistente e evite os gatilhos identificados.",
        "MODERADO": "Risco moderado detectado. Evite álcool, reduza exposição ao estresse e mantenha medicação de resgate acessível.",
        "ALTO": "Alta probabilidade de crise nas próximas 12 horas. Prepare o protocolo de oxigênio e evite todos os gatilhos conhecidos.",
        "CRÍTICO": "Crise iminente. Ative o protocolo de emergência imediatamente e entre em contato com seu neurologista."
    }
    return jsonify({"risk": risk, "level": level, "factors": factors, "recommendation": recs[level]})

@app.route("/api/ai_chat", methods=["POST"])
def ai_chat():
    msg = request.json.get("message", "").lower().strip()
    data = load_data()
    profile = data.get("profile") or {}
    name = profile.get("name", "")

    response = CLINICAL_KB["default"]
    for key, answer in CLINICAL_KB.items():
        keywords = key.split()
        if any(k in msg for k in keywords if len(k) > 3):
            response = answer
            break

    if "crise" in msg and ("agora" in msg or "estou" in msg):
        response = CLINICAL_KB["tratamento agudo"]
    if "emergência" in msg or "emergencia" in msg or "urgência" in msg:
        response = CLINICAL_KB["quando ir à emergência"]
    if "oxigênio" in msg or "oxigenio" in msg:
        response = CLINICAL_KB["oxigênio"]
    if "infarto" in msg or "cardiovascular" in msg or "coração" in msg:
        response = CLINICAL_KB["risco cardiovascular"]

    prefix = f"**{name}** — " if name else ""
    return jsonify({"response": prefix + response, "timestamp": str(datetime.datetime.now())})

@app.route("/api/get_doctors")
def get_doctors():
    return jsonify(DOCTORS)

@app.route("/api/generate_report")
def generate_report():
    data = load_data()
    profile = data.get("profile") or {}
    crises = data.get("crises", [])
    vitals = data.get("vitals", [])
    total = len(crises)
    avg_pain = round(sum(c.get("pain_level", 0) for c in crises) / max(total, 1), 1)
    trigger_counts = {}
    for c in crises:
        for t in c.get("triggers", []):
            trigger_counts[t] = trigger_counts.get(t, 0) + 1
    top_triggers = sorted(trigger_counts.items(), key=lambda x: -x[1])[:5]
    avg_bpm = round(sum(v.get("bpm", 0) for v in vitals) / max(len(vitals), 1), 1) if vitals else 0
    days = 0
    if profile.get("created_at"):
        try:
            days = (datetime.datetime.now() - datetime.datetime.fromisoformat(profile["created_at"][:19])).days
        except: pass
    return jsonify({
        "patient": profile,
        "generated_at": str(datetime.datetime.now()),
        "summary": {"total_crises": total, "avg_pain_level": avg_pain, "top_triggers": top_triggers, "avg_bpm": avg_bpm, "monitoring_days": days},
        "crises": crises,
        "vitals_summary": vitals[-20:] if vitals else []
    })

@app.route("/api/infarct_risk", methods=["POST"])
def infarct_risk():
    meds = request.json.get("medications", [])
    bpm = request.json.get("bpm", 72)
    warnings = []
    risk_level = "NORMAL"
    med_str = " ".join(m.lower() for m in meds)
    triptanos = ["sumatriptano", "zolmitriptano", "rizatriptano", "frovatriptano", "naratriptano"]
    has_triptano = any(t in med_str for t in triptanos)
    if has_triptano and bpm > 110:
        warnings.append("Frequência cardíaca elevada associada ao uso de triptano. Risco cardiovascular aumentado. Consulte seu neurologista antes da próxima dose.")
        risk_level = "ALTO"
    count_t = sum(1 for t in triptanos if t in med_str)
    if count_t > 1:
        warnings.append("Combinação de múltiplos triptanos identificada. Risco de vasoconstrição grave. Suspenda e consulte seu médico.")
        risk_level = "CRÍTICO"
    if bpm > 120:
        warnings.append("Frequência cardíaca crítica (acima de 120 bpm). Repouso imediato indicado. Se persistir, procure atendimento de emergência.")
        risk_level = "CRÍTICO"
    if not warnings:
        warnings.append("Nenhum alerta cardiovascular crítico identificado no momento. Continue o monitoramento regular.")
    return jsonify({"warnings": warnings, "risk_level": risk_level})

if __name__ == "__main__":
    print("ClusterGuard AI iniciando...")
    print("Acesse: http://localhost:5000")
    app.run(debug=False, port=5000, host='0.0.0.0')

