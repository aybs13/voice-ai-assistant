import queue
import json
import os
import sounddevice as sd
import vosk
import pyttsx3
from rich.console import Console
from commands import execute_command, listen_once

console = Console()
engine = pyttsx3.init()
q = queue.Queue()

# Create logs folder
os.makedirs("logs", exist_ok=True)
log_file = os.path.join("logs", "history.log")

# Load VOSK English model
model = vosk.Model("models/en-us")

def callback(indata, frames, time, status):
    if status:
        console.print(status, style="red")
    q.put(bytes(indata))

def speak(text):
    """TTS + console print + logging"""
    console.print(f"[bold cyan]AI:[/bold cyan] {text}")
    engine.say(text)
    engine.runAndWait()
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(f"AI: {text}\n")

def listen_input():
    """Listen once for interactive commands"""
    return listen_once()

def main():
    console.print("[green]Voice AI Assistant (English only) started.[/green]")
    console.print("Say something... (say 'exit' to quit)")

    # Initialize RawInputStream
    with sd.RawInputStream(samplerate=16000, blocksize=8000, dtype="int16",
                            channels=1, callback=callback):
        rec = vosk.KaldiRecognizer(model, 16000)
        while True:
            data = q.get()
            if rec.AcceptWaveform(data):
                result = json.loads(rec.Result())
                if result["text"]:
                    user_text = result["text"]
                    console.print(f"[yellow]You:[/yellow] {user_text}")
                    with open(log_file, "a", encoding="utf-8") as f:
                        f.write(f"You: {user_text}\n")
                    try:
                        execute_command(user_text, speak, listen_input)
                    except SystemExit:
                        speak("Shutting down Voice AI Assistant. Goodbye!")
                        break

if __name__ == "__main__":
    main()
