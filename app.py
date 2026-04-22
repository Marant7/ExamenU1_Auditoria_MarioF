from openai import OpenAI
from flask import Flask, send_from_directory, request, jsonify, Response
import re


app = Flask(__name__)

# Ruta para servir el index.html desde la carpeta dist
@app.route('/',  methods=["GET",'POST'])
def serve_index():
    return send_from_directory('dist', 'index.html')

# Ruta para servir los archivos estáticos generados
@app.route('/<path:path>')
def serve_static(path):
    return send_from_directory('dist', path)

client = OpenAI(
    base_url = 'http://localhost:11434/v1',
    api_key='ollama', # required, but unused
)

@app.route('/analizar-riesgos', methods=['POST'])
def analizar_riesgos():
    data = request.get_json()  # Obtener datos JSON enviados al endpoint
    activo = data.get('activo')  # Extraer el valor del activo
    if not activo:
        return jsonify({"error": "El campo 'activo' es necesario"}), 400
    
    riesgos, impactos = obtener_riesgos(activo)  # Llamar a la función para obtener riesgos e impactos
    return jsonify({"activo": activo, "riesgos": riesgos, "impactos": impactos})

@app.route('/sugerir-tratamiento', methods=['POST'])
def sugerir_tratamiento():
    data = request.get_json()  # Obtener datos JSON enviados al endpoint
    activo = data.get('activo')  # Extraer el valor del activo
    riesgo = data.get('riesgo')  # Extraer el valor del riesgo
    impacto = data.get('impacto')  # Extraer el valor del impacto

    # Verificar que todos los campos necesarios están presentes
    if not activo or not riesgo or not impacto:
        return jsonify({"error": "Los campos 'activo', 'riesgo' e 'impacto' son necesarios"}), 400

    # Combinar riesgo e impacto para formar la entrada completa para obtener_tratamiento
    entrada_tratamiento = f"{activo};{riesgo};{impacto}"
    tratamiento = obtener_tratamiento(entrada_tratamiento)
    
    return jsonify({"activo": activo, "riesgo": riesgo, "impacto": impacto, "tratamiento": tratamiento})


def obtener_tratamiento( riesgo ):
    try:
        response = client.chat.completions.create(
        model="llama3",
        messages=[
        {"role": "system", "content": "Responde en español, eres una herramienta para gestion de riesgos de la iso 27000, el usuario, te ingresara un asset tecnologico, un riesgo y un impacto, tu debes responder con un posible tratamiento en menos de 200 caracteres"},
        {"role": "user", "content": "mi telefono movil;Acceso no autorizado;un atacante puede acceder a la información personal y confidencial almacenada en el teléfono móvil, como números de teléfono, correos electrónicos y contraseñas"},
        {"role": "assistant",  "content": "Establecer un bloqueo de la pantalla de inicio que requiera autenticación con contraseña o huella digital" },
        {"role": "user", "content": riesgo }
        ]
        )
        return response.choices[0].message.content
    except Exception as e:
        print("MOCKING TRATAMIENTO: ", e)
        # Textos simulados en caso de que no haya conexión con Ollama
        if "base de datos" in riesgo.lower():
            return "Implementar reglas estricta de firewall y encriptar los datos at-rest."
        elif "api" in riesgo.lower():
            return "Aplicar certificados TLS/SSL, autenticación mutua y firmas digitales en los endpoints."
        elif "nas" in riesgo.lower():
            return "Establecer segmentación de la red de respaldos e implementar políticas de inmutabilidad (WORM)."
        elif "firewall" in riesgo.lower():
            return "Adoptar una estrategia de 'Denegar Todo' (Zero-Trust) y auditar las reglas ACL regularmente."
        else:
            return "Habilitar segundo factor de autenticación obligatorio y limitar los intentos de conexión fallidos."
def obtener_riesgos( activo ):
    try:
        response = client.chat.completions.create(
            model="llama3",
            messages=[
                {"role": "system", "content": "Responde en español, eres una herramienta para gestion de riesgos de la iso 27000. El usuario te ingresará un asset tecnologico y tu responderás SOLO con un JSON estricto que contenga una lista de 5 objetos, cada uno con llaves 'riesgo' e 'impacto'."},
                {"role": "user", "content": "mi raspberry pi"},
                {"role": "assistant",  "content": """[
      {"riesgo": "Acceso no autorizado", "impacto": "terceros pueden acceder a la información almacenada en el Raspberry Pi sin permiso"},
      {"riesgo": "Pérdida o daño de datos", "impacto": "los archivos y datos se pierden debido a un error en el sistema"},
      {"riesgo": "Vulnerabilidades de seguridad", "impacto": "software desactualizado con brechas explotables por atacantes"},
      {"riesgo": "Inseguridad de la conexión", "impacto": "la conexión a red interceptada permitiendo robo de datos"},
      {"riesgo": "Fallos hardware", "impacto": "daño por sobrecalentamiento o falla eléctrica del dispositivo"}
    ]""" },
                {"role": "user", "content": activo }
            ]
        )
        answer = response.choices[0].message.content
        import json
        import re
        match = re.search(r'\[.*?\]', answer, re.DOTALL)
        if match:
            data = json.loads(match.group(0))
        else:
            data = json.loads(answer)
                
        riesgos = [item.get('riesgo', 'Desconocido') for item in data]
        impactos = [item.get('impacto', 'Desconocido') for item in data]
        return riesgos, impactos
    except Exception as e:
        print("MOCKING RIESGOS: ", e)
        # Textos simulados en caso de que Ollama no esté ejecutándose
        return [
            f"Vulnerabilidad de red en {activo}",
            f"Acceso físico o remoto no autorizado",
            f"Obsolescencia del software",
            f"Ataques de denegación de servicio (DoS)",
            f"Pérdida o fuga de la información confidencial"
        ], [
            "Exposición de datos críticos hacia atacantes externos",
            "Suplantación de identidad en el servidor",
            "Múltiples brechas no parcheadas explotables rápidamente",
            "Incapacidad de usar el sistema, caída de servicios",
            "Afectación a la integridad y reputación corporativa"
        ]

#riesgos, impactos = obtener_riesgos("mi telefono movil")

if __name__ == '__main__':
    app.run(debug=True, host="0.0.0.0", port="5500")