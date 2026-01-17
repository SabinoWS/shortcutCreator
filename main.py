#!/usr/bin/env python3
"""
Shortcut Creator para Ubuntu 24
Aplicativo GUI para criar e gerenciar shortcuts no desktop
"""
import tkinter as tk
import sys
import os

# Adiciona o diretório raiz ao path para imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from gui.main_window import MainWindow


def main():
    """Função principal"""
    root = tk.Tk()
    app = MainWindow(root)
    root.mainloop()


if __name__ == "__main__":
    main()
