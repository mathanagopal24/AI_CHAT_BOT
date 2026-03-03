# 🎙️ AI Voice Assistant — Aria

## Overview
**Aria** is a fully offline AI voice assistant built with **SpeechRecognition** and **pyttsx3**. She can tell the time/date, search Wikipedia, open websites, tell jokes, perform calculations, report system stats, and more — all hands-free.

## ✨ Features
- 🎤 Real-time speech recognition (Google Speech API or offline)
- 🔊 Natural text-to-speech responses (pyttsx3)
- 🌐 Open websites (YouTube, Google, GitHub)
- 📖 Wikipedia article summaries
- 🧮 Arithmetic calculation engine
- 💻 CPU & RAM usage reporting (psutil)
- 😄 Contextual joke responses (pyjokes)
- ⏰ Time & date announcements
- 🔁 Continuous conversation loop until "bye/exit"

## 🛠️ Tech Stack
| Component       | Technology              |
|-----------------|-------------------------|
| Speech Input    | SpeechRecognition + PyAudio |
| Speech Output   | pyttsx3 (offline TTS)   |
| Wikipedia       | wikipedia-api           |
| Jokes           | pyjokes                 |
| System Stats    | psutil                  |
| Language        | Python 3.10+            |

## 📦 Installation

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

> ⚠️ **PyAudio** on Windows: Install via `pipwin install pyaudio` or download the wheel from [Gohlke's page](https://www.lfd.uci.edu/~gohlke/pythonlibs/#pyaudio).

## 🚀 How to Run

```bash
python main.py
```

Aria will greet you and start listening!

## 🗣️ Available Commands

| Say...                        | Aria does...                  |
|-------------------------------|-------------------------------|
| "What time is it?"            | Announces current time        |
| "What is today's date?"       | Announces today's date        |
| "Tell me about Python"        | Wikipedia summary             |
| "Open YouTube"                | Launches YouTube in browser   |
| "Search Google for AI news"   | Google search                 |
| "Tell me a joke"              | Tells a programmer joke       |
| "Calculate 25 times 4"        | Computes and speaks result    |
| "What's my CPU usage?"        | Reports CPU and RAM stats     |
| "Who are you?"                | Aria introduces herself       |
| "Goodbye / Exit / Bye"        | Ends the session              |

## 📄 Sample Output
```
🤖 Aria: Good morning! I'm Aria, your AI voice assistant. How can I help?
👤 You: What time is it?
🤖 Aria: The current time is 10:32 AM.
👤 You: Tell me a joke.
🤖 Aria: Why do Java developers wear glasses? Because they don't C#!
```

## 🔮 Future Improvements
- [ ] Whisper (OpenAI) for fully offline recognition
- [ ] Custom wake word ("Hey Aria")
- [ ] Calendar & reminder integration
- [ ] Smart home IoT control
- [ ] Personality customization modes
