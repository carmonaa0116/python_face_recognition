import datetime
import pyttsx3
import speech_recognition as sr
import yfinance as yf
import webbrowser
import json
import os
from gemini import ask_gemini   # Import del módulo Gemini corregido

def audio_to_text():
    r = sr.Recognizer()

    with sr.Microphone() as origin:
        r.pause_threshold = 0.8
        print('Puedes comenzar a hablar')
        audio = r.listen(origin)

        try:
            text = r.recognize_google(audio, language='es-es')
            return text
        except sr.UnknownValueError:
            print('Ups, no te entendí')
            return 'Esperando'
        except sr.RequestError:
            print('Ups, sin servicio')
            return 'Esperando'
        except Exception as e:
            print('Ups, algo ha salido mal:', e)
            return 'Esperando'

def talk(msg):
    """Función de voz más tolerante: no fuerza una voz específica del sistema."""
    newVoiceRate = 180
    engine = pyttsx3.init()
    try:
        # intentar seleccionar una voz en español si existe
        voices = engine.getProperty('voices')
        selected_voice = None
        for v in voices:
            name = (v.name or "").lower()
            # many voices expose languages as a list of bytes/strings
            langs = ""
            try:
                langs = "".join([l.decode() if isinstance(l, bytes) else str(l) for l in getattr(v, "languages", [])]).lower()
            except Exception:
                langs = ""
            if 'spanish' in name or 'es' in langs or 'es_' in langs or 'esp' in name:
                selected_voice = v.id
                break
        if selected_voice:
            engine.setProperty('voice', selected_voice)
    except Exception:
        # si algo falla con voces, se usa la voz por defecto
        pass

    try:
        engine.setProperty('rate', newVoiceRate)
    except Exception:
        pass

    engine.say(msg)
    engine.runAndWait()


def get_voices():
    engine = pyttsx3.init()
    voices = engine.getProperty('voices')
    for i, voice in enumerate(voices):
        print(f"Voz {i}")
        print(f"Id {voice.id}")
        print(f"Nombre {voice.name}")
        print(f"Idioma {getattr(voice, 'languages', None)}")
        # algunos atributos pueden no existir en todas las plataformas
        print(f"Género {getattr(voice, 'gender', 'N/A')}")
        print(f"Edad {getattr(voice, 'age', 'N/A')}")
        print(f"---------------------------")

def say_day():
    day = datetime.date.today()
    weekday = {
        0: 'Lunes',
        1: 'Martes',
        2: 'Miércoles',
        3: 'Jueves',
        4: 'Viernes',
        5: 'Sábado',
        6: 'Domingo'
    }
    talk(f'Hoy es {weekday[day.weekday()]}')

def say_hour():
    hour = datetime.datetime.now()
    talk(f'En este momento son las {hour.hour} horas y {hour.minute} minutos')

def get_last_user():
    filename = 'users.json'
    if os.path.exists(filename):
        with open(filename, 'r', encoding='utf-8') as f:
            try:
                data = json.load(f)
                if data:
                    return data[-1]["name"]
            except json.JSONDecodeError:
                return None
    return None

def saludo():
    hour = datetime.datetime.now()

    if hour.hour < 6 or hour.hour > 20:
        momento = 'Buenas noches'
    elif 6 <= hour.hour < 13:
        momento = 'Buenos días'
    else:
        momento = 'Buenas tardes'

    last_user = get_last_user()

    if last_user:
        talk(f'{momento}. Soy Lía, tu asistente personal. Eres {last_user}, ¿verdad?')
        print('Esperando confirmación de usuario...')
        respuesta_usr = audio_to_text()
        if 'no' in respuesta_usr.lower():
            talk('Lo siento, ¿podrías decirme tu nombre, por favor?')
            request_name = audio_to_text().lower()
            if(login_user(request_name)):
                talk(f'Encantada de conocerte, {request_name.capitalize()}. ¿En qué puedo ayudarte hoy?')
    else:
        talk(f'{momento}. Soy Lía, tu asistente personal. Por favor, dime en qué puedo ayudarte.')

def login_user(request_name):
    filename = 'users.json'

    # Normalizar entrada
    normalized = request_name.strip().lower()
    clean_name = normalized.capitalize()

    # Cargar archivo o crear lista vacía
    if os.path.exists(filename):
        with open(filename, 'r', encoding='utf-8') as f:
            try:
                data = json.load(f)
            except json.JSONDecodeError:
                data = []
    else:
        data = []

    # Comprobar duplicado
    if any(user.get('name', '').strip().lower() == normalized for user in data):
        talk(f'Ya hay un usuario llamado {clean_name}. Por favor, elige otro nombre.')
        return False

    # Crear entrada
    entry = {
        "timestamp": datetime.datetime.now().isoformat(),
        "name": clean_name
    }

    data.append(entry)

    # Guardar JSON
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

    talk(f'Genial, el usuario {clean_name} ha sido agregado correctamente.')
    return True

def get_stock_price(ticker):
    try:
        stock = yf.Ticker(ticker)
        history = stock.history(period="1d")
        if history.empty:
            return None
        closing_price = history['Close'].iloc[0]
        return closing_price
    except Exception as e:
        print("Error al obtener cotización:", e)
        return None

def get_ticker(msg):
    companies = {
        'AAPL': 'Apple Inc',
        'MSFT': 'Microsoft Corporation',
        'GOOGL': 'Alphabet Inc. Google',
        'AMZN': 'Amazon.com Inc',
        'META': 'Meta Plattforms, Inc (Facebook)',
        'TSLA': 'Tesla Inc.',
        'NVDA': 'NVIDIA Corporation',
        'INTC': 'Intel Corporation',
        'AMD': 'Advanced Micro Devices, Inc. (AMD)',
        'NFLX': 'Netflix, Inc',
        'CSCO': 'Cisco Systems, Inc',
        'PYPL': 'PayPal Holdings, Inc',
        'CRM': 'Salesforce, Inc',
        'ADBE': 'Adobe Inc',
        'SPOT': 'Spotify Technology S.A',
        'ZM': 'Zoom Video Comunications, Inc',
        'TWTR': 'Twitter, Inc',
    }

    for k, v in companies.items():
        if msg.lower() in v.lower() or msg.lower() == k.lower():
            return k
    return ''

def save_request(request_text):
    filename = 'requests.json'

    if os.path.exists(filename):
        with open(filename, 'r', encoding='utf-8') as f:
            try:
                data = json.load(f)
            except json.JSONDecodeError:
                data = []
    else:
        data = []

    entry = {
        "timestamp": datetime.datetime.now().isoformat(),
        "request": request_text
    }

    data.append(entry)

    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=4, ensure_ascii=False)


def requests():
    saludo()
    stop = False

    while not stop:
        request = audio_to_text()
        if not request:
            request = 'Esperando'
        request_lc = request.lower()
        save_request(request)

        if 'abrir youtube' in request_lc:
            talk('Abriendo YouTube')
            webbrowser.open('https://www.youtube.com')

        elif 'abrir navegador' in request_lc:
            talk('Abriendo navegador')
            webbrowser.open('https://www.google.com')

        elif 'qué día es hoy' in request_lc or 'que día es hoy' in request_lc:
            say_day()

        elif 'qué hora es' in request_lc or 'que hora es' in request_lc:
            say_hour()

        elif 'precio de las acciones de' in request_lc:
            company = request_lc.split('precio de las acciones de').pop().strip()
            ticker = get_ticker(company)
            if not ticker:
                talk(f'No encontré la compañía "{company}". ¿Puedes decir el ticker o el nombre exacto?')
            else:
                price = get_stock_price(ticker)
                if price is None:
                    talk(f'No he podido obtener el precio de {company} ({ticker}).')
                else:
                    talk(f'El precio de las acciones de {company} ({ticker}) es {price} euros')

        elif 'registra un usuario' in request_lc:
            talk('Genial, vamos a registrar un nuevo usuario. Por favor, dime su nombre.')
            request_name = audio_to_text().lower()
            login_user(request_name)

        # Integracion de Gemini y fallback de mensaje
        else:
            raw = ask_gemini(request)

            # Intentar interpretar JSON enviado por Gemini
            try:
                data = json.loads(raw)

                # Acción
                if data.get("type") == "action":
                    if data.get("action") == "open_url":
                        url = data.get("url", "")
                        if url:
                            talk("Claro, abriendo la página.")
                            webbrowser.open(url)
                        else:
                            talk("La acción de abrir no incluye una URL válida.")

                # Mensaje de texto normal
                elif data.get("type") == "message":
                    text = data.get("text", "No entendí la respuesta.")
                    talk(text)

                else:
                    talk("No pude interpretar la respuesta de Gemini.")

            except json.JSONDecodeError:
                # Si no es JSON, tratamos raw como texto plano
                talk("Error al decodificar la respuesta de Gemini.")
                print(raw)
            except Exception as e:
                print(f"Error de Gemini: {e}")
                talk("Ha ocurrido un error al procesar la respuesta de Gemini.")
