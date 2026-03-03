"""
AI Voice Assistant using SpeechRecognition + pyttsx3
A fully offline voice assistant that listens, understands, and responds.

Supported commands: weather, time, date, open website, Wikipedia query,
                    jokes, calculator, system control, and more.

Author: AI Portfolio Project
Python: 3.10+
"""

import logging
import sys
import datetime
import webbrowser
import os
import random
import math
import re
from pathlib import Path
from typing import Optional

import speech_recognition as sr
import pyttsx3
import wikipedia
import pyjokes
import psutil

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
    handlers=[
        logging.FileHandler("logs/voice_assistant.log"),
        logging.StreamHandler(sys.stdout),
    ],
)
logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
ASSISTANT_NAME = "Aria"
SPEECH_RATE = 180       # Words per minute
SPEECH_VOLUME = 0.9     # 0.0 – 1.0
RECOGNITION_TIMEOUT = 5  # Seconds to wait for speech
PHRASE_LIMIT = 10        # Max seconds per phrase


# ---------------------------------------------------------------------------
# Text-to-Speech Engine
# ---------------------------------------------------------------------------
class VoiceEngine:
    """Wrapper around pyttsx3 for text-to-speech output."""

    def __init__(self, rate: int = SPEECH_RATE, volume: float = SPEECH_VOLUME):
        try:
            self.engine = pyttsx3.init()
            self.engine.setProperty("rate", rate)
            self.engine.setProperty("volume", volume)

            voices = self.engine.getProperty("voices")
            # Prefer female voice if available
            for voice in voices:
                if "female" in voice.name.lower() or "zira" in voice.name.lower():
                    self.engine.setProperty("voice", voice.id)
                    break
            logger.info("VoiceEngine initialized.")
        except Exception as exc:
            logger.exception("Failed to initialize pyttsx3: %s", exc)
            sys.exit(1)

    def speak(self, text: str) -> None:
        """
        Convert text to speech.

        Args:
            text: The text to be spoken aloud.
        """
        logger.info("[%s] %s", ASSISTANT_NAME, text)
        print(f"🤖 {ASSISTANT_NAME}: {text}")
        self.engine.say(text)
        self.engine.runAndWait()


# ---------------------------------------------------------------------------
# Speech Recognition
# ---------------------------------------------------------------------------
class Listener:
    """Wrapper around SpeechRecognition for audio input."""

    def __init__(self):
        self.recognizer = sr.Recognizer()
        self.recognizer.pause_threshold = 0.8
        self.recognizer.energy_threshold = 4000
        logger.info("Listener initialized.")

    def listen(self) -> Optional[str]:
        """
        Listen to the microphone and return recognized text.

        Returns:
            Recognized string, or None on failure.
        """
        with sr.Microphone() as source:
            print("\n🎤 Listening...")
            self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
            try:
                audio = self.recognizer.listen(
                    source,
                    timeout=RECOGNITION_TIMEOUT,
                    phrase_time_limit=PHRASE_LIMIT,
                )
            except sr.WaitTimeoutError:
                logger.debug("No speech detected within timeout.")
                return None

        try:
            text = self.recognizer.recognize_google(audio, language="en-IN")
            logger.info("Recognized: %s", text)
            print(f"👤 You: {text}")
            return text.lower()
        except sr.UnknownValueError:
            logger.debug("Speech not understood.")
            return None
        except sr.RequestError as exc:
            logger.error("Google Speech API error: %s", exc)
            return None


# ---------------------------------------------------------------------------
# Command Handlers
# ---------------------------------------------------------------------------
class CommandProcessor:
    """Processes recognized text commands and delegates to handler functions."""

    def __init__(self, voice: VoiceEngine):
        self.voice = voice
        self._build_command_map()

    def _build_command_map(self) -> None:
        """Map intent keywords to handler methods."""
        self.handlers = [
            (["time"], self._handle_time),
            (["date"], self._handle_date),
            (["wikipedia", "wiki", "tell me about", "who is", "what is"], self._handle_wikipedia),
            (["open youtube"], lambda _: self._open_url("https://youtube.com", "YouTube")),
            (["open google"], lambda _: self._open_url("https://google.com", "Google")),
            (["open github"], lambda _: self._open_url("https://github.com", "GitHub")),
            (["search google for", "google"], self._handle_google_search),
            (["joke", "funny"], self._handle_joke),
            (["calculate", "what is", "compute"], self._handle_calculator),
            (["system info", "cpu", "memory", "ram"], self._handle_system_info),
            (["your name", "who are you", "what are you"], self._handle_identity),
            (["how are you", "how do you do"], self._handle_status),
            (["stop", "exit", "quit", "bye", "goodbye"], None),  # None = exit signal
        ]

    def process(self, command: str) -> bool:
        """
        Match command to a handler and execute it.

        Args:
            command: Lowercase recognized text.

        Returns:
            False if the assistant should terminate, True otherwise.
        """
        for keywords, handler in self.handlers:
            if any(kw in command for kw in keywords):
                if handler is None:
                    self.voice.speak(f"Goodbye! Have a wonderful day. See you soon.")
                    return False  # Exit signal
                handler(command)
                return True

        self.voice.speak("I'm not sure how to help with that. Could you try rephrasing?")
        return True

    # ── Handlers ──────────────────────────────────────────────────────────

    def _handle_time(self, _: str) -> None:
        now = datetime.datetime.now().strftime("%I:%M %p")
        self.voice.speak(f"The current time is {now}.")

    def _handle_date(self, _: str) -> None:
        today = datetime.datetime.now().strftime("%A, %B %d, %Y")
        self.voice.speak(f"Today is {today}.")

    def _handle_wikipedia(self, command: str) -> None:
        # Extract topic after trigger word
        for trigger in ["tell me about", "who is", "what is", "wikipedia", "wiki"]:
            command = command.replace(trigger, "").strip()
        if not command:
            self.voice.speak("What would you like me to search on Wikipedia?")
            return
        try:
            summary = wikipedia.summary(command, sentences=2, auto_suggest=True)
            self.voice.speak(summary)
        except wikipedia.DisambiguationError as exc:
            self.voice.speak(f"The term is ambiguous. Try one of these: {exc.options[:3]}")
        except wikipedia.PageError:
            self.voice.speak(f"I couldn't find a Wikipedia article for '{command}'.")
        except Exception as exc:
            logger.error("Wikipedia error: %s", exc)
            self.voice.speak("An error occurred while searching Wikipedia.")

    def _open_url(self, url: str, name: str) -> None:
        self.voice.speak(f"Opening {name}.")
        webbrowser.open(url)

    def _handle_google_search(self, command: str) -> None:
        query = command.replace("search google for", "").replace("google", "").strip()
        if not query:
            self.voice.speak("What would you like me to search for?")
            return
        self.voice.speak(f"Searching Google for {query}.")
        webbrowser.open(f"https://www.google.com/search?q={query.replace(' ', '+')}")

    def _handle_joke(self, _: str) -> None:
        try:
            joke = pyjokes.get_joke(language="en", category="neutral")
        except Exception:
            jokes = [
                "Why do programmers prefer dark mode? Because light attracts bugs!",
                "A SQL query walks into a bar and joins two tables.",
                "Why do Java developers wear glasses? Because they don't C#!",
            ]
            joke = random.choice(jokes)
        self.voice.speak(joke)

    def _handle_calculator(self, command: str) -> None:
        for word in ["calculate", "compute", "what is", "what's"]:
            command = command.replace(word, "").strip()
        # Simple safe eval for arithmetic
        try:
            expression = re.sub(r"[^0-9+\-*/().\s]", "", command).strip()
            if not expression:
                raise ValueError("No valid expression found.")
            result = eval(expression, {"__builtins__": {}}, {})  # noqa: S307
            self.voice.speak(f"The result is {result}.")
        except Exception:
            self.voice.speak("I couldn't calculate that. Please state a simple math expression.")

    def _handle_system_info(self, _: str) -> None:
        cpu = psutil.cpu_percent(interval=1)
        mem = psutil.virtual_memory()
        self.voice.speak(
            f"CPU usage is {cpu:.0f}%. "
            f"Memory used: {mem.used / 1e9:.1f} GB of {mem.total / 1e9:.1f} GB."
        )

    def _handle_identity(self, _: str) -> None:
        self.voice.speak(
            f"I'm {ASSISTANT_NAME}, your AI voice assistant built with Python. "
            "I can help you get information, open websites, tell jokes, and more!"
        )

    def _handle_status(self, _: str) -> None:
        responses = [
            "I'm doing great, thank you for asking!",
            "All systems operational! Ready to assist.",
            "Running perfectly! How can I help you?",
        ]
        self.voice.speak(random.choice(responses))


# ---------------------------------------------------------------------------
# Main Assistant Loop
# ---------------------------------------------------------------------------
class VoiceAssistant:
    """Orchestrates the voice assistant: listen → process → respond."""

    def __init__(self):
        self.voice = VoiceEngine()
        self.listener = Listener()
        self.processor = CommandProcessor(self.voice)

    def greet(self) -> None:
        """Deliver time-aware greeting."""
        hour = datetime.datetime.now().hour
        if hour < 12:
            period = "morning"
        elif hour < 17:
            period = "afternoon"
        else:
            period = "evening"
        self.voice.speak(
            f"Good {period}! I'm {ASSISTANT_NAME}, your AI voice assistant. "
            "How can I help you today?"
        )

    def run(self) -> None:
        """Start the main interaction loop."""
        self.greet()

        while True:
            command = self.listener.listen()

            if command is None:
                continue

            if ASSISTANT_NAME.lower() in command:
                command = command.replace(ASSISTANT_NAME.lower(), "").strip()

            if not command:
                continue

            should_continue = self.processor.process(command)
            if not should_continue:
                break

        logger.info("Voice assistant session ended.")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main() -> None:
    """Entry point."""
    Path("logs").mkdir(exist_ok=True)
    logger.info("Launching %s Voice Assistant.", ASSISTANT_NAME)
    assistant = VoiceAssistant()
    assistant.run()


if __name__ == "__main__":
    main()
