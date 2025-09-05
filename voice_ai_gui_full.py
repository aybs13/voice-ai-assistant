import sys
import threading
import queue
import json
import sounddevice as sd
import vosk
import pyttsx3
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QTextEdit,
    QPushButton, QLineEdit, QLabel, QScrollArea, QGroupBox, QGridLayout, QMessageBox
)
from PyQt5.QtCore import Qt
from commands_multitask import execute_command_multitask

# ------------------- Initialization -------------------
engine = pyttsx3.init()
q = queue.Queue()

# Load VOSK model
model = vosk.Model("models/en-us")

def speak(text):
    engine.say(text)
    engine.runAndWait()

# ------------------- Audio Callback -------------------
def callback(indata, frames, time, status):
    if status:
        print(status)
    q.put(bytes(indata))

# ------------------- Voice Recognition Thread -------------------
def recognize_audio(text_widget):
    rec = vosk.KaldiRecognizer(model, 16000)
    with sd.RawInputStream(samplerate=16000, blocksize=8000, dtype="int16",
                           channels=1, callback=callback):
        while True:
            data = q.get()
            if rec.AcceptWaveform(data):
                result = json.loads(rec.Result())
                if result["text"]:
                    text_widget.append(f"[Voice] {result['text']}")
                    execute_command_multitask(result["text"], speak)

# ------------------- GUI -------------------
class VoiceAIFullGUI(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Voice AI Assistant - Full GUI")
        self.setGeometry(150, 150, 800, 600)
        main_layout = QVBoxLayout()

        # Label
        self.label = QLabel("Voice AI Assistant (English, Multitask)")
        self.label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(self.label)

        # Text output / history
        self.text_output = QTextEdit()
        self.text_output.setReadOnly(True)
        main_layout.addWidget(self.text_output)

        # Manual input
        input_layout = QHBoxLayout()
        self.input_line = QLineEdit()
        self.input_line.setPlaceholderText("Type command here...")
        self.run_button = QPushButton("Run Command")
        input_layout.addWidget(self.input_line)
        input_layout.addWidget(self.run_button)
        main_layout.addLayout(input_layout)
        self.run_button.clicked.connect(self.run_manual_command)

        # --- Buttons for categories ---
        button_layout = QGridLayout()

        # System
        sys_buttons = {
            "Time": "time",
            "Date": "date",
            "Shutdown": "shutdown",
            "Restart": "restart"
        }
        for i, (text, cmd) in enumerate(sys_buttons.items()):
            btn = QPushButton(text)
            btn.clicked.connect(lambda checked, c=cmd: self.send_command(c))
            button_layout.addWidget(btn, 0, i)

        # Apps
        app_buttons = {
            "Browser": "open browser",
            "YouTube": "open youtube",
            "GitHub": "open github"
        }
        for i, (text, cmd) in enumerate(app_buttons.items()):
            btn = QPushButton(text)
            btn.clicked.connect(lambda checked, c=cmd: self.send_command(c))
            button_layout.addWidget(btn, 1, i)

        # Media
        media_buttons = {
            "Play Music": "play music",
            "Pause": "pause music",
            "Resume": "resume music",
            "Stop": "stop music",
            "Vol Up": "volume up",
            "Vol Down": "volume down"
        }
        for i, (text, cmd) in enumerate(media_buttons.items()):
            btn = QPushButton(text)
            btn.clicked.connect(lambda checked, c=cmd: self.send_command(c))
            button_layout.addWidget(btn, 2, i)

        # File operations
        file_buttons = {
            "List Files": "list files",
            "Copy File": "copy file source to dest",
            "Move File": "move file source to dest",
            "Delete File": "delete file filename"
        }
        for i, (text, cmd) in enumerate(file_buttons.items()):
            btn = QPushButton(text)
            btn.clicked.connect(lambda checked, c=cmd: self.send_command(c))
            button_layout.addWidget(btn, 3, i)

        # Internet
        internet_buttons = {
            "Search Google": "search for Python",
            "Weather": "weather Toraja",
            "News": "news"
        }
        for i, (text, cmd) in enumerate(internet_buttons.items()):
            btn = QPushButton(text)
            btn.clicked.connect(lambda checked, c=cmd: self.send_command(c))
            button_layout.addWidget(btn, 4, i)

        main_layout.addLayout(button_layout)
        self.setLayout(main_layout)

        # Start voice recognition in background thread
        threading.Thread(target=recognize_audio, args=(self.text_output,), daemon=True).start()

    def run_manual_command(self):
        cmd = self.input_line.text()
        if cmd.strip():
            self.text_output.append(f"[Manual] {cmd}")
            threading.Thread(target=execute_command_multitask, args=(cmd, speak), daemon=True).start()
            self.input_line.clear()

    def send_command(self, cmd):
        self.text_output.append(f"[Button] {cmd}")
        threading.Thread(target=execute_command_multitask, args=(cmd, speak), daemon=True).start()


# ------------------- Main -------------------
if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = VoiceAIFullGUI()
    window.show()
    sys.exit(app.exec_())
