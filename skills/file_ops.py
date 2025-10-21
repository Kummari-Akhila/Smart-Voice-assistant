from tkinter import Tk
from tkinter.filedialog import askopenfilename
import os
import subprocess
import platform

def choose_and_open_file():
    """Open a file chooser dialog and open the selected file."""
    root = Tk()
    root.withdraw()
    filepath = askopenfilename(title="Select a file to open")
    if not filepath:
        return None

    system = platform.system()
    try:
        if system == "Windows":
            os.startfile(filepath)
        elif system == "Darwin":
            subprocess.call(["open", filepath])
        else:
            subprocess.call(["xdg-open", filepath])
        return filepath
    except Exception as e:
        print("Could not open file:", e)
        return None
