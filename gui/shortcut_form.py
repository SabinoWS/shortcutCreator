"""
Formulário para criação e edição de shortcuts
"""
import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional, Callable
import os

from core.shortcut import Shortcut
from gui.icon_selector import IconSelector

class ShortcutForm(tk.Toplevel):
    """Janela de formulário para criar/editar shortcuts"""
    
    def __init__(self, parent, on_save: Callable[[Shortcut], None], shortcut: Optional[Shortcut] = None):
        super().__init__(parent)
        self.title("Criar Novo Shortcut" if not shortcut else "Editar Shortcut")
        self.geometry("500x350")
        self.resizable(False, False)
        
        self.on_save = on_save
        self.shortcut = shortcut
        
        # Variáveis de controle
        self.var_name = tk.StringVar(value=shortcut.name if shortcut else "")
        
        # Define se é link (True) ou App (False)
        is_link = (shortcut.type == 'Link') if shortcut else False
        self.var_is_link = tk.BooleanVar(value=is_link)
        
        self.var_exec = tk.StringVar(value=shortcut.exec_command if shortcut else "")
        self.var_url = tk.StringVar(value=shortcut.url if shortcut else "")
        self.var_icon = tk.StringVar(value=shortcut.icon if shortcut else "")
        
        # Fechar com ESC
        self.bind('<Escape>', lambda e: self.destroy())
        
        self._create_widgets()
        self._on_type_change() # Ajustar visibilidade inicial dos campos
        
        # Centralizar na janela pai
        self.geometry(f"+{parent.winfo_rootx() + 50}+{parent.winfo_rooty() + 50}")
        
        # Make modal (só depois de estar visível)
        self.wait_visibility()
        self.grab_set()

    def _create_widgets(self):
        main_frame = ttk.Frame(self, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Grid layout
        main_frame.columnconfigure(1, weight=1)
        
        # Nome
        ttk.Label(main_frame, text="Nome:").grid(row=0, column=0, sticky=tk.W, pady=5)
        ttk.Entry(main_frame, textvariable=self.var_name).grid(row=0, column=1, sticky=(tk.W, tk.E), pady=5)
        
        # Tipo (Toggle)
        # Checkbutton que alterna entre Modo Aplicativo e Modo Link
        toggle_frame = ttk.Frame(main_frame)
        toggle_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=10)
        
        self.chk_type = ttk.Checkbutton(
            toggle_frame, 
            text="Criar atalho para site/URL?", 
            variable=self.var_is_link,
            command=self._on_type_change,
            style='Switch.TCheckbutton' # Tenta usar estilo switch se disponível, senão fallback
        )
        self.chk_type.pack(side=tk.LEFT)
        
        # Comando (Apenas para Application)
        self.lbl_exec = ttk.Label(main_frame, text="Comando:")
        self.ent_exec = ttk.Entry(main_frame, textvariable=self.var_exec)
        
        # URL (Apenas para Link) - Será posicionado dinamicamente
        self.lbl_url = ttk.Label(main_frame, text="URL:")
        self.ent_url = ttk.Entry(main_frame, textvariable=self.var_url)
        
        # Ícone
        icon_frame = ttk.Frame(main_frame)
        icon_frame.grid(row=4, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        
        ttk.Label(icon_frame, text="Ícone (opcional):").pack(side=tk.LEFT)
        ttk.Entry(icon_frame, textvariable=self.var_icon).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        ttk.Button(icon_frame, text="Buscar", width=10, command=self._open_icon_selector).pack(side=tk.LEFT)
        
        # Botões
        btn_frame = ttk.Frame(main_frame)
        btn_frame.grid(row=5, column=0, columnspan=2, pady=20)
        
        ttk.Button(btn_frame, text="Cancelar", command=self.destroy).pack(side=tk.RIGHT, padx=5)
        ttk.Button(btn_frame, text="Salvar", command=self._save).pack(side=tk.RIGHT, padx=5)

    def _on_type_change(self):
        """Alterna entre campos de Comando e URL baseado no Tipo"""
        is_link = self.var_is_link.get()
        
        if not is_link: # Application
            self.lbl_url.grid_remove()
            self.ent_url.grid_remove()
            
            self.lbl_exec.grid(row=2, column=0, sticky=tk.W, pady=5)
            self.ent_exec.grid(row=2, column=1, sticky=(tk.W, tk.E), pady=5)
            self.lbl_exec.configure(text="Comando:")
        else: # Link
            self.lbl_exec.grid_remove()
            self.ent_exec.grid_remove()
            
            self.lbl_url.grid(row=2, column=0, sticky=tk.W, pady=5)
            self.ent_url.grid(row=2, column=1, sticky=(tk.W, tk.E), pady=5)

    def _open_icon_selector(self):
        """Abre o seletor de ícones"""
        def on_icon_selected(icon_name):
            self.var_icon.set(icon_name)
            
        IconSelector(self, on_icon_selected)

    def _save(self):
        """Valida e salva o shortcut"""
        name = self.var_name.get().strip()
        is_link = self.var_is_link.get()
        dtype = 'Link' if is_link else 'Application'
        
        if not name:
            messagebox.showwarning("Aviso", "O campo Nome é obrigatório.")
            return
            
        shortcut_data = Shortcut(
            name=name,
            type=dtype,
            icon=self.var_icon.get().strip() or None
        )
        
        if dtype == 'Application':
            command = self.var_exec.get().strip()
            if not command:
                messagebox.showwarning("Aviso", "O campo Comando é obrigatório para aplicativos.")
                return
            shortcut_data.exec_command = command
        else: # Link
            url = self.var_url.get().strip()
            if not url:
                messagebox.showwarning("Aviso", "O campo URL é obrigatório para links.")
                return
            shortcut_data.url = url
            
        # Preserva o file_path se for edição
        if self.shortcut:
            shortcut_data.file_path = self.shortcut.file_path
            
        self.on_save(shortcut_data)
        self.destroy()
