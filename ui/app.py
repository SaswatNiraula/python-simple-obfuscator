import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from pathlib import Path

from protection.fileobfuscator import Obfuscator

BG = "#0a0a0a"
FG = "#eeeeee"
MUTED = "#808080"
PRIMARY = "#fab283"
ACCENT = "#9d7cd8"
PANEL = "#171717"
BORDER = "#2b2b2b"

class App(tk.Tk):
    def __init__(self):
        super().__init__()

        self.currentFile = None
        self.hideStrings = tk.BooleanVar(value=True)
        self.hideFlow = tk.BooleanVar(value=False)
        self.hideNames = tk.BooleanVar(value=True)
        self.hideProxy = tk.BooleanVar(value=True)

        self.title("Python Simple Obfuscator")
        self.geometry("520x440")
        self.resizable(False, False)
        self.configure(bg=BG)

        self.buildUi()

    def buildUi(self):
        
        mainFrame = tk.Frame(self, bg=BG, padx=24, pady=22)
        mainFrame.pack(fill="both", expand=True)

        header = tk.Label(mainFrame, text="Python Simple Obfuscator",
                          bg=BG, fg=FG, font=("Segoe UI", 16, "bold"))
        header.pack(anchor="w")

        sub = tk.Label(mainFrame,
                       text="Hides every string in a .py file using base64 + bytes.",
                       bg=BG, fg=MUTED, font=("Segoe UI", 9))
        sub.pack(anchor="w", pady=(2, 20))

        openBtn = tk.Button(mainFrame, text="Open .py file",
                            command=self.openFile,
                            bg=PANEL, fg=FG, activebackground="#222222",
                            activeforeground=FG, relief="flat",
                            padx=14, pady=6, cursor="hand2",
                            font=("Segoe UI", 10))
        openBtn.pack(anchor="w", fill="x")

        self.status = tk.StringVar(value="No file loaded.")
        statusLabel = tk.Label(mainFrame, textvariable=self.status,
                               bg=BG, fg=MUTED, font=("Segoe UI", 9))
        statusLabel.pack(anchor="w", pady=(10, 18))

        optionsFrame = tk.Frame(mainFrame, bg=BG)
        optionsFrame.pack(anchor="w", pady=(0, 16))

        stringsCheck = tk.Checkbutton(optionsFrame,
                                      text="String obfuscation (base64)",
                                      variable=self.hideStrings,
                                      bg=BG, fg=FG, selectcolor="#111111",
                                      activebackground=BG, activeforeground=FG,
                                      relief="flat", cursor="hand2",
                                      font=("Segoe UI", 9))
        stringsCheck.pack(anchor="w")

        flowCheck = tk.Checkbutton(optionsFrame,
                                   text="Control flow obfuscation",
                                   variable=self.hideFlow,
                                   bg=BG, fg=FG, selectcolor="#111111",
                                   activebackground=BG, activeforeground=FG,
                                   relief="flat", cursor="hand2",
                                   font=("Segoe UI", 9))
        flowCheck.pack(anchor="w", pady=(4, 0))

        namesCheck = tk.Checkbutton(optionsFrame,
                                    text="Name obfuscation",
                                    variable=self.hideNames,
                                    bg=BG, fg=FG, selectcolor="#111111",
                                    activebackground=BG, activeforeground=FG,
                                    relief="flat", cursor="hand2",
                                    font=("Segoe UI", 9))
        namesCheck.pack(anchor="w", pady=(4, 0))

        proxyCheck = tk.Checkbutton(optionsFrame,
                                    text="Function proxy obfuscation",
                                    variable=self.hideProxy,
                                    bg=BG, fg=FG, selectcolor="#111111",
                                    activebackground=BG, activeforeground=FG,
                                    relief="flat", cursor="hand2",
                                    font=("Segoe UI", 9))
        proxyCheck.pack(anchor="w", pady=(4, 0))

        obfuscateBtn = tk.Button(mainFrame, text="Obfuscate file",
                                 command=self.obfuscate,
                                 bg=PRIMARY, fg="#0a0a0a",
                                 activebackground="#ffc9a8", activeforeground="#0a0a0a",
                                 relief="flat", padx=14, pady=8, cursor="hand2",
                                 font=("Segoe UI", 11, "bold"))
        obfuscateBtn.pack(anchor="w", fill="x")

        note = tk.Label(mainFrame,
                        text="Obfuscated copy is written next to the original file.",
                        bg=BG, fg=MUTED, font=("Segoe UI", 8))
        note.pack(anchor="w", pady=(16, 0))

    def openFile(self):

        f = filedialog.askopenfilename(
            title="Choose a Python file",
            filetypes=[("Python files", "*.py"), ("All files", "*.*")],
        )
        if not f:
            return

        self.currentFile = Path(f)
        self.status.set("Loaded: " + self.currentFile.name)

    def obfuscate(self):
        if self.currentFile is None:
            messagebox.showwarning("No file", "Open a .py file first.")
            return

        try:
            obfuscator = Obfuscator()
            outputFile = obfuscator.saveFile(self.currentFile,
                                             self.hideStrings.get(),
                                             self.hideFlow.get(),
                                             self.hideNames.get(),
                                             self.hideProxy.get())
        except SyntaxError:
            messagebox.showerror("Invalid Python", "Could not read this file as Python.")
            return
        except UnicodeDecodeError:
            messagebox.showerror("Encoding error", "Only UTF-8 files are supported.")
            return

        self.status.set("Done! Wrote " + outputFile.name + " in the same folder.")
