import os
from flask import Flask, request, jsonify
from dotenv import load_dotenv
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient

load_dotenv()

app = Flask(__name__, static_folder="static")

project = AIProjectClient(
    endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"],
    credential=DefaultAzureCredential()
)

AGENTS = {
    "agente1": os.environ["AGENT_1_NAME"],
    "agente2": os.environ["AGENT_2_NAME"]
}

@app.get("/")
def inicio():
    return app.send_static_file("index.html")

@app.post("/api/chat")
def chat():
    data = request.get_json(silent=True) or {}
    agent_key = data.get("agent")
    message = data.get("message")

    if agent_key not in AGENTS:
        return jsonify({"error": "Agente no válido"}), 400
    if not isinstance(message, str) or not message.strip():
        return jsonify({"error": "Mensaje no válido"}), 400

    try:
        client = project.get_openai_client()
        response = client.responses.create(
            input=message.strip(),
            extra_body={
                "agent_reference": {
                    "name": AGENTS[agent_key],
                    "type": "agent_reference"
                }
            }
        )
        return jsonify({
            "reply": response.output_text or "Sin respuesta"
        })
    except Exception:
        app.logger.exception("Error al consultar Foundry")
        return jsonify({
            "error": "No se pudo consultar el agente"
        }), 502

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
