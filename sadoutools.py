import tkinter as tk

from ui.app import SadouToolsApp


def main():
    root = tk.Tk()
    app = SadouToolsApp(root)
    root.mainloop()


if __name__ == '__main__':
    main()