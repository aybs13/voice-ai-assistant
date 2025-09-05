import sys
import threading
import queue
import json
import sounddevice as sd
import vosk
import pyttsx3
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QTextEdit,
    QPushButton, QLineEdit, QLabel, QGridLayout, QInputDialog, QMessageBox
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
class VoiceAIPopupGUI(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Voice AI Assistant - Popup GUI")
        self.setGeometry(150, 150, 850, 600)
        main_layout = QVBoxLayout()

        # Label
        self.label = QLabel("Voice AI Assistant (English, Multitask, Popup Input)")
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

        # File operations (popup)
        file_buttons = {
            "List Files": self.popup_list_files,
            "Copy File": self.popup_copy_file,
            "Move File": self.popup_move_file,
            "Delete File": self.popup_delete_file
        }
        for i, (text, func) in enumerate(file_buttons.items()):
            btn = QPushButton(text)
            btn.clicked.connect(func)
            button_layout.addWidget(btn, 3, i)

        # Internet (popup)
        internet_buttons = {
            "Search Google": self.popup_search_google,
            "Weather": self.popup_weather,
            "News": "news"
        }
        for i, func in enumerate(internet_buttons.items()):
            btn = QPushButton(func if isinstance(func,str) else i)
            if isinstance(func,str):
                btn.clicked.connect(lambda checked, c=func: self.send_command(c))
            else:
                btn.clicked.connect(func)
            button_layout.addWidget(btn, 4, i)

        main_layout.addLayout(button_layout)
        self.setLayout(main_layout)

        # Start voice recognition in background thread
        threading.Thread(target=recognize_audio, args=(self.text_output,), daemon=True).start()

    # ------------------- Button helpers with popup -------------------
    def popup_copy_file(self):
        src, ok1 = QInputDialog.getText(self, "Copy File", "Enter source file path:")
        if ok1 and src:
            dst, ok2 = QInputDialog.getText(self, "Copy File", "Enter destination path:")
            if ok2 and dst:
                cmd = f"copy file {src} to {dst}"
                self.send_command(cmd)

    def popup_move_file(self):
        src, ok1 = QInputDialog.getText(self, "Move File", "Enter source file path:")
        if ok1 and src:
            dst, ok2 = QInputDialog.getText(self, "Move File", "Enter destination path:")
            if ok2 and dst:
                cmd = f"move file {src} to {dst}"
                self.send_command(cmd)

    def popup_delete_file(self):
        path, ok = QInputDialog.getText(self, "Delete File", "Enter file path to delete:")
        if ok and path:
            cmd = f"delete file {path}"
            self.send_command(cmd)

    def popup_list_files(self):
        path, ok = QInputDialog.getText(self, "List Files", "Enter directory path (leave empty for current):")
        cmd = f"list files {path}" if path else "list files"
        if ok:
            self.send_command(cmd)

    def popup_search_google(self):
        query, ok = QInputDialog.getText(self, "Search Google", "Enter search query:")
        if ok and query:
            cmd = f"search for {query}"
            self.send_command(cmd)

    def popup_weather(self):
        city, ok = QInputDialog.getText(self, "Weather", "Enter city name:")
        if ok:
            city = city if city.strip() else "Toraja"
            cmd = f"weather {city}"
            self.send_command(cmd)

    # ------------------- Core methods -------------------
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
    window = VoiceAIPopupGUI()
    window.show()
    sys.exit(app.exec_())
