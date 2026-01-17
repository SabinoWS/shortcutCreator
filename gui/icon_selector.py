"""
Diálogo para seleção de ícone a partir de aplicações instaladas
"""
import tkinter as tk
from tkinter import ttk
from typing import Callable, Optional
from core.icon_manager import IconManager

class IconSelector(tk.Toplevel):
    def __init__(self, parent, on_select: Callable[[str], None]):
        super().__init__(parent)
        self.title("Selecionar Ícone de Aplicação")
        self.geometry("400x500")
        self.on_select = on_select
        
        self.icon_manager = IconManager()
        self.all_apps = []
        
        # Fechar com ESC
        self.bind('<Escape>', lambda e: self.destroy())
        
        self._create_widgets()
        self._load_apps()
        
        # Centralizar
        self.geometry(f"+{parent.winfo_rootx() + 50}+{parent.winfo_rooty() + 50}")
        
        # Make modal (só depois de estar visível)
        self.wait_visibility()
        self.grab_set()

    def _create_widgets(self):
        # Campo de busca
        search_frame = ttk.Frame(self, padding="10")
        search_frame.pack(fill=tk.X)
        
        ttk.Label(search_frame, text="Buscar:").pack(side=tk.LEFT)
        self.var_search = tk.StringVar()
        self.var_search.trace('w', self._on_search)
        ttk.Entry(search_frame, textvariable=self.var_search).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        
        # Lista
        list_frame = ttk.Frame(self, padding="10")
        list_frame.pack(fill=tk.BOTH, expand=True)
        
        columns = ('Nome', 'Ícone')
        self.tree = ttk.Treeview(list_frame, columns=columns, show='headings')
        self.tree.heading('Nome', text='Aplicação')
        self.tree.heading('Ícone', text='Nome do Ícone')
        self.tree.column('Nome', width=200, stretch=True)
        self.tree.column('Ícone', width=100, stretch=True)
        
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Bind double click
        self.tree.bind('<Double-1>', self._on_confirm)
        
        # Botões
        btn_frame = ttk.Frame(self, padding="10")
        btn_frame.pack(fill=tk.X)
        
        ttk.Button(btn_frame, text="Cancelar", command=self.destroy).pack(side=tk.RIGHT, padx=5)
        ttk.Button(btn_frame, text="Selecionar", command=self._on_confirm).pack(side=tk.RIGHT, padx=5)

    def _load_apps(self):
        self.all_apps = self.icon_manager.list_installed_apps()
        self._update_list(self.all_apps)

    def _update_list(self, apps):
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        for app in apps:
            self.tree.insert('', tk.END, values=(app['name'], app['icon']))

    def _on_search(self, *args):
        query = self.var_search.get().lower()
        if not query:
            self._update_list(self.all_apps)
            return
            
        filtered = [
            app for app in self.all_apps 
            if query in app['name'].lower() or query in app['icon'].lower()
        ]
        self._update_list(filtered)

    def _on_confirm(self, event=None):
        selection = self.tree.selection()
        if not selection:
            return
            
        item = self.tree.item(selection[0])
        icon_name = item['values'][1] # Coluna Icone
        
        self.on_select(icon_name)
        self.destroy()
