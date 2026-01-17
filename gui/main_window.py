"""
Janela principal da aplicação
"""
import tkinter as tk
from tkinter import ttk, messagebox
from typing import List, Optional
import subprocess

from core.desktop_manager import DesktopManager
from core.shortcut import Shortcut
from gui.shortcut_form import ShortcutForm
from utils.icon_loader import IconLoader


class MainWindow:
    """Janela principal do aplicativo"""
    
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Shortcut Creator - Ubuntu")
        self.root.geometry("800x600")
        
        self.desktop_manager = DesktopManager()
        self.icon_loader = IconLoader()
        self.shortcuts: List[Shortcut] = []
        
        self._create_widgets()
        self._load_shortcuts()
    
    def _create_widgets(self):
        """Cria os widgets da interface"""
        
        # Frame principal
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configurar grid para expandir
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(1, weight=1)
        
        # Título
        title_label = ttk.Label(
            main_frame,
            text="Shortcuts do Desktop",
            font=("Arial", 16, "bold")
        )
        title_label.grid(row=0, column=0, pady=(0, 10))
        
        # Frame para informações do desktop
        info_frame = ttk.LabelFrame(main_frame, text="Informações", padding="5")
        info_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        info_frame.columnconfigure(0, weight=1)
        
        desktop_path = self.desktop_manager.get_desktop_path()
        path_label = ttk.Label(
            info_frame,
            text=f"Diretório Desktop: {desktop_path}",
            font=("Arial", 9)
        )
        path_label.grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)
        
        # Frame para a lista de shortcuts
        list_frame = ttk.LabelFrame(main_frame, text="Shortcuts Encontrados", padding="5")
        list_frame.grid(row=2, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        list_frame.columnconfigure(0, weight=1)
        list_frame.rowconfigure(0, weight=1)
        
        # Treeview para exibir shortcuts
        # show='tree headings' é necessário para mostrar a coluna #0 (ícone) + colunas de dados
        columns = ('Nome', 'Tipo', 'Comando/URL') 
        self.tree = ttk.Treeview(list_frame, columns=columns) # show default is 'tree headings'
        
        # Permitir deletar com a tecla Delete
        self.tree.bind('<Delete>', self._on_delete_click)
        
        # Permitir editar com clique duplo
        self.tree.bind('<Double-1>', self._on_double_click)
        
        # Configurar colunas
        # Configurar colunas
        # A coluna #0 é a árvore principal, vamos usá-la APENAS para o ícone
        self.tree.heading('#0', text='')
        self.tree.heading('Nome', text='Nome')
        self.tree.heading('Tipo', text='Tipo')
        self.tree.heading('Comando/URL', text='Comando / URL')
        
        # Coluna #0 estreita apenas para o ícone
        self.tree.column('#0', width=40, anchor=tk.CENTER, stretch=False) 
        self.tree.column('Nome', width=200, anchor=tk.W)
        self.tree.column('Tipo', width=100, anchor=tk.CENTER)
        self.tree.column('Comando/URL', width=400, anchor=tk.W)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        # Frame para botões
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=3, column=0, pady=(0, 10))
        
        # Botão Adicionar
        add_btn = ttk.Button(
            button_frame,
            text="Adicionar Shortcut",
            command=self._open_add_dialog
        )
        add_btn.pack(side=tk.LEFT, padx=5)
        
        # Botão Editar
        edit_btn = ttk.Button(
            button_frame,
            text="Editar",
            command=self._on_edit_click
        )
        edit_btn.pack(side=tk.LEFT, padx=5)

        # Botão Duplicar
        duplicate_btn = ttk.Button(
            button_frame,
            text="Duplicar",
            command=self._on_duplicate_click
        )
        duplicate_btn.pack(side=tk.LEFT, padx=5)

        # Botão Testar
        test_btn = ttk.Button(
            button_frame,
            text="Testar",
            command=self._on_test_click
        )
        test_btn.pack(side=tk.LEFT, padx=5)
        
        # Botão Remover
        delete_btn = ttk.Button(
            button_frame,
            text="Remover",
            command=self._on_delete_click
        )
        delete_btn.pack(side=tk.LEFT, padx=5)
        
        # Botão atualizar
        refresh_btn = ttk.Button(
            button_frame,
            text="Atualizar Lista",
            command=self._load_shortcuts
        )
        refresh_btn.pack(side=tk.LEFT, padx=5)
        
        # Label de status
        self.status_label = ttk.Label(
            main_frame,
            text="",
            font=("Arial", 9),
            foreground="gray"
        )
        self.status_label.grid(row=4, column=0)

        # Botão Sair (Vermelho)
        close_button = tk.Button(
            main_frame,
            text="Sair",
            bg="#dc3545", # Vermelho
            fg="white",
            font=("Arial", 10, "bold"),
            command=self.root.destroy,
            padx=15,
            pady=5,
            relief=tk.FLAT,
            cursor="hand2"
        )
        close_button.grid(row=5, column=0, sticky=tk.W, pady=(10, 0))
    
    def _load_shortcuts(self):
        """Carrega e exibe os shortcuts do desktop"""
        # Limpar lista atual
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Carregar shortcuts
        try:
            self.shortcuts = self.desktop_manager.list_shortcuts()
            
            if not self.shortcuts:
                self.status_label.config(
                    text="Nenhum shortcut encontrado no desktop.",
                    foreground="orange"
                )
            else:
                # Adicionar à treeview
                for shortcut in self.shortcuts:
                    # Determinar o que exibir na coluna Comando/URL
                    command_or_url = ""
                    if shortcut.type == 'Link' and shortcut.url:
                        command_or_url = shortcut.url
                    elif shortcut.exec_command:
                        command_or_url = shortcut.exec_command
                    
                    # Carregar ícone (ou padrão se falhar/vazio)
                    icon_img = self.icon_loader.load_icon(shortcut.icon)
                        
                    self.tree.insert(
                        '',
                        tk.END,
                        text='', # Coluna #0 apenas para imagem
                        image=icon_img, # load_icon agora garante retorno (pelo menos o padrão)
                        values=(
                            shortcut.name, # Nome agora em coluna separada
                            shortcut.type,
                            command_or_url
                        )
                    )
                
                self.status_label.config(
                    text=f"Encontrados {len(self.shortcuts)} shortcut(s) no desktop.",
                    foreground="green"
                )
        
        except Exception as e:
            messagebox.showerror(
                "Erro",
                f"Erro ao carregar shortcuts:\n{str(e)}"
            )
            self.status_label.config(
                text=f"Erro ao carregar shortcuts: {str(e)}",
                foreground="red"
            )

    def _open_add_dialog(self):
        """Abre o diálogo para adicionar novo shortcut"""
        ShortcutForm(self.root, self._on_shortcut_saved)

    def _on_shortcut_saved(self, shortcut: Shortcut):
        """Callback chamado quando um shortcut é salvo"""
        try:
            # Se for edição e o nome mudou, o arquivo antigo ainda existe
            # O DesktopManager.create_shortcut cria um NOVO arquivo baseado no nome
            # Precisamos remover o antigo se o caminho mudou
            
            old_path = shortcut.file_path
            new_path = self.desktop_manager.create_shortcut(shortcut)
            
            # Se tínhamos um path antigo e ele é diferente do novo (renomeação)
            if old_path and old_path != new_path:
                self.desktop_manager.remove_shortcut(old_path)
            
            messagebox.showinfo("Sucesso", f"Shortcut '{shortcut.name}' salvo com sucesso!")
            self._load_shortcuts() # Recarrega a lista
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao criar shortcut:\n{str(e)}")

    def _get_selected_shortcut(self) -> Optional[Shortcut]:
        """Retorna o shortcut selecionado na treeview"""
        selection = self.tree.selection()
        if not selection:
            return None
        
        # O iid do treeview items é o índice na lista (ou podemos buscar)
        # Como limpamos e repopulamos, a ordem deve bater, mas vamos garantir
        # Vamos assumir que inserimos na ordem da lista self.shortcuts
        
        # Na inserção (_load_shortcuts), não definimos iid explicito, tkinter gera I001, etc.
        # Vamos mudar _load_shortcuts para usar o índice como iid para facilitar
        # OU: iteramos para achar. Mas usar indice é mais rapido.
        
        # Abordagem segura: Pegar valores e buscar na lista? Não, nomes podem duplicar (tecnicamente)
        # Vamos simplificar: O index da treeview bate com self.shortcuts VISUALMENTE
        # item = self.tree.item(selection[0])
        # values = item['values']
        
        # Melhor: index da row
        index = self.tree.index(selection[0])
        if 0 <= index < len(self.shortcuts):
            return self.shortcuts[index]
        return None

    def _get_selected_shortcuts(self) -> List[Shortcut]:
        """Retorna lista de shortcuts selecionados (múltiplos)"""
        selection = self.tree.selection()
        selected = []
        for item_id in selection:
            index = self.tree.index(item_id)
            if 0 <= index < len(self.shortcuts):
                selected.append(self.shortcuts[index])
        return selected

    def _on_edit_click(self):
        """Abre formulário de edição"""
        shortcut = self._get_selected_shortcut()
        if not shortcut:
            messagebox.showwarning("Aviso", "Selecione um shortcut para editar.")
            return
            
        ShortcutForm(self.root, self._on_shortcut_saved, shortcut)

    def _on_duplicate_click(self):
        """Duplica o shortcut selecionado com sufixo numérico"""
        shortcut = self._get_selected_shortcut()
        if not shortcut:
            messagebox.showwarning("Aviso", "Selecione um shortcut para duplicar.")
            return
            
        # Determinar base do nome (remove sufixos existentes tipo " (2)")
        import re
        base_name = re.sub(r'\s*\(\d+\)$', '', shortcut.name)
        
        # Encontrar próximo número disponível
        existing_names = set(s.name.lower() for s in self.shortcuts)
        counter = 2
        new_name = f"{base_name} ({counter})"
        
        while new_name.lower() in existing_names:
            counter += 1
            new_name = f"{base_name} ({counter})"
            
        # Criar clone
        new_shortcut = Shortcut(
            name=new_name,
            type=shortcut.type,
            exec_command=shortcut.exec_command,
            url=shortcut.url,
            icon=shortcut.icon
        )
        
        try:
            self.desktop_manager.create_shortcut(new_shortcut)
            messagebox.showinfo("Sucesso", f"Atalho duplicado como '{new_name}'!")
            self._load_shortcuts()
        except Exception as e:
            messagebox.showerror("Erro de Duplicação", f"Falha ao duplicar:\n{e}")

    def _on_test_click(self):
        """Testa o shortcut selecionado (executa comando ou abre URL)"""
        shortcut = self._get_selected_shortcut()
        if not shortcut:
            messagebox.showwarning("Aviso", "Selecione um shortcut para testar.")
            return

        try:
            if shortcut.type == 'Link':
                # Tentar abrir URL
                # Usamos xdg-open que é padrão em Linux
                subprocess.Popen(['xdg-open', shortcut.url], start_new_session=True)
            else:
                # Executar comando
                # Usamos shell=True para suportar argumentos complexos como no terminal
                subprocess.Popen(shortcut.exec_command, shell=True, start_new_session=True)
        except Exception as e:
            messagebox.showerror("Erro de Teste", f"Falha ao iniciar teste:\n{e}")

    def _on_double_click(self, event):
        """Manipula clique duplo na lista"""
        # Identificar item sob o mouse em vez de confiar apenas na seleção
        item_id = self.tree.identify_row(event.y)
        if item_id:
            # Garantir seleção
            self.tree.selection_set(item_id)
            self.tree.focus(item_id)
            # Abrir edição
            self._on_edit_click()

    def _on_delete_click(self, event=None):
        """Remove o(s) shortcut(s) selecionado(s)"""
        shortcuts = self._get_selected_shortcuts()
        
        if not shortcuts:
            messagebox.showwarning("Aviso", "Selecione pelo menos um shortcut para remover.")
            return
            
        count = len(shortcuts)
        if count == 1:
            msg = f"Tem certeza que deseja remover o shortcut '{shortcuts[0].name}'?\nArquivo: {shortcuts[0].file_path}"
        else:
            msg = f"Tem certeza que deseja remover os {count} shortcuts selecionados?"
            
        confirm = messagebox.askyesno("Confirmar Remoção", msg)
        
        if confirm:
            success_count = 0
            for shortcut in shortcuts:
                if shortcut.file_path and self.desktop_manager.remove_shortcut(shortcut.file_path):
                    success_count += 1
            
            if success_count == count:
                if count > 1:
                    messagebox.showinfo("Sucesso", f"{count} shortcuts removidos com sucesso!")
                else:
                    messagebox.showinfo("Sucesso", "Shortcut removido com sucesso!")
            else:
                 messagebox.showwarning("Aviso", f"{success_count} de {count} shortcuts foram removidos.")
                 
            self._load_shortcuts()
