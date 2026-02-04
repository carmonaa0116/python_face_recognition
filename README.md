# 🎙️ Python Face & Voice Assistant
**Reconocimiento de voz y automatización con yfinance y pywhatkit.**

Este proyecto es un asistente inteligente capaz de interpretar comandos de voz para realizar tareas cotidianas, como consultar datos financieros en tiempo real y automatizar interacciones en la web.

## ✨ Características
* **Reconocimiento de voz:** Interfaz natural para ejecutar comandos.
* **Consultas Financieras:** Obtención de precios de acciones y datos de mercado mediante `yfinance`.
* **Automatización Web:** Envío de mensajes y búsquedas automáticas con `pywhatkit`.
* **Modularidad:** Código preparado para añadir nuevas habilidades fácilmente.

## 🚀 Instalación

1.  **Clona el repositorio:**
    ```bash
    git clone [https://github.com/carmonaa0116/python_face_recognition.git](https://github.com/carmonaa0116/python_face_recognition.git)
    cd python_face_recognition
    ```

2.  **Crea un entorno virtual:**
    ```bash
    python -m venv venv
    # En Windows:
    venv\Scripts\activate
    # En macOS/Linux:
    source venv/bin/activate
    ```

3.  **Instala las dependencias:**
    ```bash
    pip install -r requirements.txt
    ```
    
## 🛠️ Tecnologías y Librerías
* **Procesamiento de Voz:** `SpeechRecognition` y `PyAudio`.
* **Síntesis de Voz (TTS):** `pyttsx3`.
* **Finanzas:** `yfinance` para datos bursátiles en tiempo real.
* **Web Scraping:** `BeautifulSoup4` y `requests`.
* **Análisis de Datos:** `pandas` y `numpy`.
* **Base de Datos:** `peewee` (ORM).