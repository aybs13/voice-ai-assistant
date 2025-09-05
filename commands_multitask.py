# commands_multitask.py
import os
import shutil
import webbrowser
import datetime
import pygame
from ctypes import cast, POINTER
from comtypes import CLSCTX_ALL
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
from internet_commands import search_google, get_weather, get_news

# Initialize pygame mixer
pygame.mixer.init()

# ------------------- SYSTEM -------------------
def get_time():
    return f"The current time is {datetime.datetime.now().strftime('%H:%M:%S')}"

def get_date():
    return f"Today's date is {datetime.date.today().strftime('%B %d, %Y')}"

def shutdown():
    return "System shutdown initiated (simulation)."

def restart():
    return "System restart initiated (simulation)."

# ------------------- APPS -------------------
def open_browser():
    webbrowser.open("https://www.google.com")
    return "Opening browser"

def open_youtube():
    webbrowser.open("https://www.youtube.com")
    return "Opening YouTube"

def open_github():
    webbrowser.open("https://www.github.com")
    return "Opening GitHub"

# ------------------- FILES -------------------
def list_files(path="."):
    try:
        files = os.listdir(path)
        return "Files in directory:\n" + "\n".join(files)
    except Exception as e:
        return f"Error: {str(e)}"

def copy_file(src, dst):
    try:
        shutil.copy(src, dst)
        return f"Copied file from {src} to {dst}"
    except Exception as e:
        return f"Error copying file: {str(e)}"

def move_file(src, dst):
    try:
        shutil.move(src, dst)
        return f"Moved file from {src} to {dst}"
    except Exception as e:
        return f"Error moving file: {str(e)}"

def delete_file(path):
    try:
        os.remove(path)
        return f"Deleted file: {path}"
    except Exception as e:
        return f"Error deleting file: {str(e)}"

# ------------------- MEDIA -------------------
def play_music(file="music.mp3"):
    try:
        pygame.mixer.music.load(file)
        pygame.mixer.music.play()
        return f"Playing {file}"
    except Exception as e:
        return f"Error playing music: {str(e)}"

def pause_music():
    pygame.mixer.music.pause()
    return "Music paused"

def unpause_music():
    pygame.mixer.music.unpause()
    return "Music resumed"

def stop_music():
    pygame.mixer.music.stop()
    return "Music stopped"

def set_volume(level: float):
    try:
        devices = AudioUtilities.GetSpeakers()
        interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
        volume = cast(interface, POINTER(IAudioEndpointVolume))
        volume.SetMasterVolumeLevelScalar(level, None)
        return f"Volume set to {int(level*100)}%"
    except Exception as e:
        return f"Error setting volume: {str(e)}"

# ------------------- MULTITASK PARSER -------------------
def execute_command_multitask(command: str, speak):
    """
    Split command by 'and', then execute each sequentially.
    """
    commands = [c.strip() for c in command.lower().split(" and ")]
    for cmd in commands:
        response = execute_single_command(cmd)
        if response:
            speak(response)
        if response == "Goodbye!":
            raise SystemExit

# ------------------- SINGLE COMMAND -------------------
def execute_single_command(cmd: str):
    # System
    if "time" in cmd:
        return get_time()
    elif "date" in cmd:
        return get_date()
    elif "shutdown" in cmd:
        return shutdown()
    elif "restart" in cmd:
        return restart()

    # Apps
    elif "open browser" in cmd:
        return open_browser()
    elif "open youtube" in cmd:
        return open_youtube()
    elif "open github" in cmd:
        return open_github()

    # Files
    elif "list files" in cmd:
        return list_files()
    elif "copy file" in cmd:
        try:
            parts = cmd.split()
            src = parts[2]
            dst = parts[-1]
            return copy_file(src, dst)
        except:
            return "Usage: copy file [source] to [destination]"
    elif "move file" in cmd:
        try:
            parts = cmd.split()
            src = parts[2]
            dst = parts[-1]
            return move_file(src, dst)
        except:
            return "Usage: move file [source] to [destination]"
    elif "delete file" in cmd:
        try:
            parts = cmd.split()
            path = parts[-1]
            return delete_file(path)
        except:
            return "Usage: delete file [filename]"

    # Media
    elif "play music" in cmd:
        return play_music()
    elif "pause music" in cmd:
        return pause_music()
    elif "resume music" in cmd or "unpause music" in cmd:
        return unpause_music()
    elif "stop music" in cmd:
        return stop_music()
    elif "volume up" in cmd:
        return set_volume(0.8)
    elif "volume down" in cmd:
        return set_volume(0.3)

    # Internet
    elif "search for" in cmd:
        query = cmd.replace("search for", "").strip()
        return search_google(query)
    elif "weather" in cmd:
        city = cmd.replace("weather", "").strip()
        return get_weather(city if city else "Toraja")
    elif "news" in cmd:
        return get_news()

    # Exit
    elif "exit" in cmd or "quit" in cmd:
        return "Goodbye!"

    # Unknown
    else:
        return "Sorry, I don’t understand that command yet."
