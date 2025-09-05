import os
import datetime
import json

# Path untuk menyimpan to-do list
TODO_FILE = "todo_list.json"

def load_todo():
    if os.path.exists(TODO_FILE):
        with open(TODO_FILE, "r") as f:
            return json.load(f)
    return []

def save_todo(todos):
    with open(TODO_FILE, "w") as f:
        json.dump(todos, f, indent=2)

# ================= INTERACTIVE COMMANDS =================
def create_folder_interactive(speak, listen_input):
    speak("What should be the name of the new folder?")
    folder_name = listen_input()
    if folder_name:
        os.makedirs(folder_name, exist_ok=True)
        speak(f"Folder '{folder_name}' has been created.")

def create_file_interactive(speak, listen_input):
    speak("What should be the name of the new file?")
    file_name = listen_input()
    if file_name:
        with open(file_name, "w") as f:
            speak("What content should I write in the file?")
            content = listen_input()
            if content:
                f.write(content)
        speak(f"File '{file_name}' has been created.")

def delete_file_interactive(speak, listen_input):
    speak("Which file do you want to delete?")
    file_name = listen_input()
    if file_name and os.path.exists(file_name):
        speak(f"Are you sure you want to delete '{file_name}'? Say yes or no.")
        confirm = listen_input()
        if confirm.lower() in ["yes", "yeah", "y"]:
            os.remove(file_name)
            speak(f"File '{file_name}' has been deleted.")
        else:
            speak("Delete operation cancelled.")
    else:
        speak("File not found.")

def add_todo_interactive(speak, listen_input):
    todos = load_todo()
    speak("What task should I add to your to-do list?")
    task = listen_input()
    if task:
        todos.append({"task": task, "created_at": str(datetime.datetime.now())})
        save_todo(todos)
        speak(f"Task '{task}' has been added to your to-do list.")

def show_todo_interactive(speak, _listen_input=None):
    todos = load_todo()
    if todos:
        speak("Your to-do list includes:")
        for idx, t in enumerate(todos, 1):
            speak(f"{idx}. {t['task']}")
    else:
        speak("Your to-do list is empty.")
