import os
from dotenv import load_dotenv

# Intentamos importar google.generativeai de forma segura.
# Nota: antiguamente algunos ejemplos usaban "from google.generativeai import errors"
# pero ese nombre puede no estar presente en la versión instalada, por eso lo evitamos.
try:
    import google.generativeai as genai
except Exception as e:
    genai = None
    _IMPORT_ERROR = e

load_dotenv()
gemini_api_key = os.getenv('GEMINI_API_KEY')

# Configurar si la librería está disponible
if genai is not None and gemini_api_key:
    try:
        # Algunas versiones usan genai.configure(...)
        if hasattr(genai, "configure"):
            genai.configure(api_key=gemini_api_key)
    except Exception:
        # no fatal: seguimos adelante y dejaremos que las llamadas fallen de forma controlada
        pass

SYSTEM_INSTRUCTIONS = """
Eres un asistente para un sistema de voz que puede ejecutar acciones.

Cuando el usuario pida algo que implique abrir una página o un servicio,
devuelve SIEMPRE un JSON con el siguiente formato exacto:

{
  "type": "action",
  "action": "open_url",
  "url": "https://..."
}

Ejemplos:
- "abre google maps" → abrir https://maps.google.com
- "quiero ver donde está el mercadona" → abrir https://www.mercadona.es
- "abre la página del banco santander" → abrir https://www.bancosantander.es

Si la petición NO implica acción, responde:
{
  "type": "message",
  "text": "respuesta en texto"
}

No añadas nada más. No uses comillas raras.
"""

def ask_gemini(prompt: str) -> str:
    """Llama a la API de Gemini (si está disponible). Devuelve texto o un JSON en string.
       Si no existe la librería o la clave, devuelve un mensaje claro de error para que
       el asistente lo lea y no se produzca una excepción.
    """
    if genai is None:
        return '{"type": "message", "text": "La librería google.generativeai no está instalada en este entorno."}'

    if not gemini_api_key:
        return '{"type": "message", "text": "No se encontró la variable de entorno GEMINI_API_KEY."}'

    try:
        # Algunos SDKs exponen GenetativeModel, otros no. Intentamos un enfoque flexible.
        # Si la versión instalada soporta genai.GenerativeModel:
        if hasattr(genai, "GenerativeModel"):
            try:
                model = genai.GenerativeModel("gemini-pro")
                # generate_content puede devolver distintos tipos de objeto según la versión.
                response = model.generate_content(SYSTEM_INSTRUCTIONS + "\nUsuario: " + prompt)
            except Exception as inner_e:
                # fallback: intentar llamar a genai.generate o similar
                try:
                    response = genai.generate(model="gemini-pro", prompt=SYSTEM_INSTRUCTIONS + "\nUsuario: " + prompt)
                except Exception as e2:
                    raise inner_e from e2
        else:
            # si la librería no tiene GenerativeModel, intentar genai.generate
            response = genai.generate(model="gemini-pro", prompt=SYSTEM_INSTRUCTIONS + "\nUsuario: " + prompt)

        # Extraer texto de la respuesta de forma tolerante
        # 1) si tiene .text
        if hasattr(response, 'text'):
            return response.text
        # 2) si es dict-like con 'candidates' o 'output'
        if isinstance(response, dict):
            # posible estructura: {'candidates': [{'content': {'text': '...'}}]}
            if 'candidates' in response and isinstance(response['candidates'], list) and response['candidates']:
                cand = response['candidates'][0]
                # buscar texto dentro del candidato
                if isinstance(cand, dict):
                    # content.text o output_text
                    if 'content' in cand and isinstance(cand['content'], dict) and 'text' in cand['content']:
                        return cand['content']['text']
                    if 'text' in cand:
                        return cand['text']
            # otras posibles claves
            if 'output' in response:
                out = response['output']
                if isinstance(out, str):
                    return out
                if isinstance(out, dict) and 'text' in out:
                    return out['text']

        # 3) si es una cadena
        if isinstance(response, str):
            return response

        # 4) fallback: devolver representación segura
        return '{"type": "message", "text": "Gemini respondió en un formato inesperado."}'

    except Exception as e:
        # devolver un JSON seguro como string para que la parte que procesa respuestas lo muestre por voz
        safe_msg = str(e).replace('"', "'")
        return f'{{"type": "message", "text": "Error con Gemini: {safe_msg}"}}'
