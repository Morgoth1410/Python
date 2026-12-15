import tkinter as tk
import random

class Application(tk.Frame):

    def __init__(self, master=None, title="Application"):
        tk.Frame.__init__(self, master)
        self.master = master
        self.master.title(title)
        self.master.rowconfigure(0, weight=1)
        self.master.columnconfigure(0, weight=1)
        self.grid(sticky=tk.NSEW)
        self.create_widgets()

    def create_widgets(self):
        self.rowconfigure(0, minsize=100, weight=1) # Tworzy rząd

        self.columnconfigure(0, minsize=100, weight=1) # trzy kolumny w rzędzie
        self.columnconfigure(1, minsize=50, weight=0) # Odstęp
        self.columnconfigure(2, minsize=100, weight=1)
        self.button = tk.Button(self, text="roll", command=self.roll)
        self.button.grid(row=0, column=0, sticky=tk.NSEW)
        self.label = tk.Label(self, text="0")
        self.label.grid(row = 0, column=2, sticky=tk.NSEW)

    def roll(self): # Generujemy liczbe od 1 do 6
        self.num = random.randint(1, 6)
        self.label["text"] = self.num

if __name__ == "__main__":
    root = tk.Tk()
    app = Application(root)
    root.mainloop()