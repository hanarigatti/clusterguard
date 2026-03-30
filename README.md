# 🧠 ClusterGuard AI
### Inovação em Cefaleia em Salvas — por Yohana Rigatti

---

## 📦 COMO INSTALAR E RODAR NO VS CODE

### 1. Pré-requisito: Python 3.8+
Baixe em: https://python.org

### 2. Abra a pasta no VS Code
```
File > Open Folder > selecione a pasta clusterguard
```

### 3. Abra o Terminal integrado
```
Terminal > New Terminal  (ou Ctrl+`)
```

### 4. Instale as dependências
```bash
pip install -r requirements.txt
```

### 5. Rode o app
```bash
python app.py
```

### 6. Abra no navegador
```
http://localhost:5000
```

---

## ✅ FUNCIONALIDADES IMPLEMENTADAS

| Módulo | Status | Descrição |
|--------|--------|-----------|
| 📋 Pré-consulta | ✅ | Formulário inicial de diagnóstico |
| 🎯 Risco preditivo | ✅ | Algoritmo que calcula % risco de crise |
| 🚨 Modo SOS | ✅ | Protocolo emergência + timer 15min oxigênio |
| 🌬️ Guia de respiração | ✅ | Animação de respiração durante crise |
| 🗺️ Mapa anatômico | ✅ | Cabeça 3D SVG clicável para marcar dor |
| 📊 Escala analógica | ✅ | Slider 0-10 de dor com interpretação |
| ❤️ Sinais vitais (BPM) | ✅ | Manual + simulação via câmera |
| ⚠️ Alerta cardiovascular | ✅ | Verifica risco com medicamentos em uso |
| 📝 Histórico de crises | ✅ | Registro com gatilhos, sintomas, dor |
| 📈 Tendências de gatilhos | ✅ | Gráfico dos gatilhos mais frequentes |
| 🤖 IA pré-atendimento | ✅ | Chat com orientações clínicas |
| 💊 Adesão medicamentosa | ✅ | Checklist diário de medicamentos |
| 📄 Relatório clínico | ✅ | Exportável como PDF (via impressão) |
| 🔔 Notificações de risco | ✅ | Alertas na tela quando risco alto |
| 📞 SOS SAMU | ✅ | Link direto para ligar 192 |

---

## 🔮 PRÓXIMOS PASSOS (para app mobile real)

1. **Integração Ajovy/Triptano** — Rastreamento automático de doses
2. **Apple HealthKit / Google Fit** — BPM real via relógio
3. **Push Notifications** — Alertas no celular mesmo com app fechado
4. **FHIR/HL7** — Exportação para prontuário médico
5. **Modelo ML real** — Treinar com base de dados de cefaleia em salvas
6. **Visão computacional** — Detectar ptose pela câmera frontal

---

## 👩‍💻 Desenvolvido por
**Yohana Machado Rigatti** — Girls Mídias  
Nível de excelência hospitalar: Sírio-Libanês & Einstein
