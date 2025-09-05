import os
import shutil
import webbrowser
import datetime
import pygame
from ctypes import cast, POINTER
from comtypes import CLSCTX_ALL
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
from internet_commands import search_google, get_weather, get_news
from interactive_commands import (
    create_folder_interactive,
    create_file_interactive,
    delete_file_interactive,
    add_todo_interactive,
    show_todo_interactive
)

# Initialize pygame mixer (for music)
pygame.mixer.init()

# ================= Helper for interactive voice input =================
import queue
import json
import sounddevice as sd
import vosk

q_tmp = queue.Queue()
model_tmp = vosk.Model("models/en-us")

def callback_once(indata, frames, time, status):
    q_tmp.put(bytes(indata))

def listen_once():
    rec = vosk.KaldiRecognizer(model_tmp, 16000)
    result_text = ""
    with sd.RawInputStream(samplerate=16000, blocksize=8000, dtype="int16",
                            channels=1, callback=callback_once):
        while True:
            data = q_tmp.get()
            if rec.AcceptWaveform(data):
                result = json.loads(rec.Result())
                result_text = result.get("text", "")
                break
    return result_text

# ================= System / App / File / Media =================
def shutdown(): return "System shutdown initiated (simulation)."
def restart(): return "System restart initiated (simulation)."
def get_time(): return f"The current time is {datetime.datetime.now().strftime('%H:%M:%S')}"
def get_date(): return f"Today's date is {datetime.date.today().strftime('%B %d, %Y')}"
def open_browser(): webbrowser.open("https://www.google.com"); return "Opening Google."
def open_youtube(): webbrowser.open("https://www.youtube.com"); return "Opening YouTube."
def open_github(): webbrowser.open("https://www.github.com"); return "Opening GitHub."
def list_files(path="."): return "\n".join(os.listdir(path)) if os.path.exists(path) else "Path not found."
def copy_file(src,dst): shutil.copy(src,dst); return f"Copied {src} to {dst}"
def move_file(src,dst): shutil.move(src,dst); return f"Moved {src} to {dst}"
def delete_file(path): os.remove(path); return f"Deleted {path}"
def play_music(file="music.mp3"): pygame.mixer.music.load(file); pygame.mixer.music.play(); return f"Playing {file}"
def pause_music(): pygame.mixer.music.pause(); return "Music paused."
def unpause_music(): pygame.mixer.music.unpause(); return "Music resumed."
def stop_music(): pygame.mixer.music.stop(); return "Music stopped."
def set_volume(level: float):
    devices = AudioUtilities.GetSpeakers()
    interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
    volume = cast(interface, POINTER(IAudioEndpointVolume))
    volume.SetMasterVolumeLevelScalar(level, None)
    return f"Volume set to {int(level*100)}%"

# ================= Execute Command =================
def execute_command(command, speak, listen_input=None):
    cmd = command.lower()

    # ---- Interactive Commands ----
    if "create folder" in cmd:
        create_folder_interactive(speak, listen_input)
    elif "create file" in cmd:
        create_file_interactive(speak, listen_input)
    elif "delete file" in cmd:
        delete_file_interactive(speak, listen_input)
    elif "add task" in cmd or "add todo" in cmd:
        add_todo_interactive(speak, listen_input)
    elif "show tasks" in cmd or "show todo" in cmd:
        show_todo_interactive(speak)

    # ---- Internet Commands ----
    elif "google" in cmd or "search for" in cmd:
        query = cmd.replace("google","").replace("search for","").strip()
        speak(search_google(query))
    elif "weather" in cmd or "cuaca" in cmd:
        city = cmd.replace("weather","").replace("cuaca","").strip() or "Toraja"
        speak(get_weather(city))
    elif "news" in cmd or "berita" in cmd:
        speak(get_news())

    # ---- System ----
    elif "shutdown" in cmd:
        speak(shutdown())
    elif "restart" in cmd:
        speak(restart())
    elif "time" in cmd:
        speak(get_time())
    elif "date" in cmd:
        speak(get_date())

    # ---- Apps ----
    elif "open browser" in cmd:
        speak(open_browser())
    elif "open youtube" in cmd:
        speak(open_youtube())
    elif "open github" in cmd:
        speak(open_github())

    # ---- File Operations ----
    elif "list files" in cmd:
        speak(list_files())
    elif "copy file" in cmd:
        parts = cmd.split()
        if len(parts) >= 4: speak(copy_file(parts[2], parts[-1]))
        else: speak("Usage: copy file [source] to [destination]")
    elif "move file" in cmd:
        parts = cmd.split()
        if len(parts) >= 4: speak(move_file(parts[2], parts[-1]))
        else: speak("Usage: move file [source] to [destination]")
    elif "delete file" in cmd:
        parts = cmd.split()
        if len(parts) >= 3: speak(delete_file(parts[-1]))
        else: speak("Usage: delete file [filename]")

    # ---- Media ----
    elif "play music" in cmd: speak(play_music())
    elif "pause music" in cmd: speak(pause_music())
    elif "resume music" in cmd or "unpause music" in cmd: speak(unpause_music())
    elif "stop music" in cmd: speak(stop_music())
    elif "volume up" in cmd: speak(set_volume(0.8))
    elif "volume down" in cmd: speak(set_volume(0.3))

    # ---- Exit ----
    elif "exit" in cmd or "quit" in cmd:
        speak("Goodbye!")
        raise SystemExit

    # ---- Unknown ----
    else:
        speak("Sorry, I don’t understand that command yet.")
