"""
Gerenciador de arquivos .desktop no diretório Desktop
"""
import os
from pathlib import Path
from typing import List, Optional
from configparser import ConfigParser

from .shortcut import Shortcut


class DesktopManager:
    """Gerencia a leitura e escrita de arquivos .desktop"""
    
    def __init__(self):
        self.desktop_path = self._get_desktop_path()
    
    def _get_desktop_path(self) -> Path:
        """
        Obtém o caminho do diretório Desktop do usuário.
        Verifica primeiro XDG_DESKTOP_DIR, depois usa ~/Desktop
        """
        # Tenta obter da variável de ambiente XDG
        xdg_desktop = os.environ.get('XDG_DESKTOP_DIR')
        if xdg_desktop:
            path = Path(xdg_desktop).expanduser()
            if path.exists():
                return path
        
        # Fallback para ~/Desktop
        home = Path.home()
        
        # Lista de possíveis nomes do diretório Desktop
        possible_names = ['Desktop', 'Área de Trabalho', 'Área de trabalho']
        
        for name in possible_names:
            desktop = home / name
            if desktop.exists() and desktop.is_dir():
                return desktop
        
        # Se nenhum existir, retorna Desktop (será criado se necessário)
        return home / 'Desktop'
    
    def get_desktop_path(self) -> Path:
        """Retorna o caminho do diretório Desktop"""
        return self.desktop_path
    
    def list_shortcuts(self) -> List[Shortcut]:
        """
        Lista todos os arquivos .desktop no diretório Desktop
        
        Returns:
            Lista de objetos Shortcut
        """
        shortcuts = []
        
        if not self.desktop_path.exists():
            return shortcuts
        
        # Busca todos os arquivos .desktop
        for file_path in self.desktop_path.glob('*.desktop'):
            try:
                shortcut = self._read_desktop_file(file_path)
                if shortcut:
                    shortcuts.append(shortcut)
            except Exception as e:
                # Ignora arquivos corrompidos ou inválidos
                print(f"Erro ao ler {file_path}: {e}")
                continue
        
        return shortcuts
    
    def _read_desktop_file(self, file_path: Path) -> Optional[Shortcut]:
        """
        Lê um arquivo .desktop e retorna um objeto Shortcut
        
        Args:
            file_path: Caminho do arquivo .desktop
            
        Returns:
            Objeto Shortcut ou None se houver erro
        """
        try:
            # ConfigParser interpreta % como placeholders, então precisamos
            # desabilitar a interpolação para arquivos .desktop
            parser = ConfigParser(interpolation=None)
            parser.read(file_path, encoding='utf-8')
            
            if 'Desktop Entry' not in parser:
                return None
            
            entry = parser['Desktop Entry']
            
            # Campos obrigatórios
            name = entry.get('Name', 'Sem nome')
            entry_type = entry.get('Type', 'Application')
            
            # Campos opcionais
            exec_command = entry.get('Exec', None)
            
            # Limpar wrappers conhecidos para exibir apenas o comando real na UI
            if exec_command:
                # Remover wrapper /bin/sh -c "..."
                if exec_command.startswith('/bin/sh -c "') and exec_command.endswith('"'):
                    exec_command = exec_command[12:-1].replace('\\"', '"')
                # Remover wrapper /usr/bin/env
                elif exec_command.startswith('/usr/bin/env '):
                    exec_command = exec_command.replace('/usr/bin/env ', '', 1)
                    
            url = entry.get('URL', None)
            icon = entry.get('Icon', None)
            
            # Verificar se é um "Fake Link" (Application que roda xdg-open)
            custom_type = entry.get('X-Shortcut-Type', None)
            custom_url = entry.get('X-Shortcut-URL', None)
            
            if custom_type == 'Link' and custom_url:
                entry_type = 'Link'
                url = custom_url
            
            # Remove códigos de escape do Exec (como %u, %f, %F, etc) para exibição
            # Mas mantém o comando completo para referência
            display_command = exec_command
            
            shortcut = Shortcut(
                name=name,
                type=entry_type,
                exec_command=display_command,
                url=url,
                icon=icon,
                file_path=str(file_path)
            )
            
            return shortcut
            
        except Exception as e:
            print(f"Erro ao processar {file_path}: {e}")
            return None
    
    def shortcut_exists(self, name: str) -> bool:
        """
        Verifica se já existe um shortcut com o nome especificado
        
        Args:
            name: Nome do shortcut
            
        Returns:
            True se existe, False caso contrário
        """
        shortcuts = self.list_shortcuts()
        for shortcut in shortcuts:
            if shortcut.name.lower() == name.lower():
                return True
        return False
    
    def create_shortcut(self, shortcut: Shortcut) -> str:
        """
        Cria um arquivo .desktop a partir do objeto Shortcut
        
        Args:
            shortcut: Objeto com os dados do shortcut
            
        Returns:
            Caminho do arquivo criado
        """
        # Sanitizar nome do arquivo
        safe_name = "".join([c for c in shortcut.name if c.isalnum() or c in (' ', '-', '_')]).strip()
        safe_name = safe_name.replace(' ', '_').lower()
        if not safe_name:
            safe_name = "shortcut"
            
        filename = f"{safe_name}.desktop"
        file_path = self.desktop_path / filename
        
        # Conteúdo do arquivo
        content = [
            "[Desktop Entry]",
            "Version=1.0",
            f"Name={shortcut.name}"
        ]
        
        if shortcut.type == 'Application':
            # Tenta resolver o caminho absoluto se for apenas um comando simples (ex: "pkill")
            # O GNOME exige caminhos absolutos para segurança e validação
            final_exec = self._resolve_executable_path(shortcut.exec_command)
            content.append(f"Exec={final_exec}")
            content.append("Type=Application")
            content.append("Terminal=false") 
        elif shortcut.type == 'Link':
            # FIX para GNOME: "Type=Link" é problemático e muitas vezes gera "Broken Desktop File"
            # Solução robusta: Usar Type=Application que roda xdg-open
            content.append(f"Exec=xdg-open {shortcut.url}")
            content.append("Type=Application") # Força Application mesmo sendo URL visualmente
            content.append("Terminal=false")
            # Adiciona X-Shortcut-Type para sabermos depois que era um Link
            content.append("X-Shortcut-Type=Link")
            content.append(f"X-Shortcut-URL={shortcut.url}")
        else:
             content.append(f"Type={shortcut.type}")

        if shortcut.type == 'Link' and not shortcut.icon:
            content.append("Icon=text-html")
        elif shortcut.icon:
            content.append(f"Icon={shortcut.icon}")
            
        # Escrever arquivo
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write('\n'.join(content))
            f.write('\n')
            
        # Permissões: Como agora tudo é Application, SEMPRE precisa de +x
        try:
            current_mode = os.stat(file_path).st_mode
            os.chmod(file_path, current_mode | 0o111) # +x
        except Exception as e:
            print(f"Aviso: Não foi possível alterar permissões: {e}")
            
        return str(file_path)

    def _resolve_executable_path(self, command: str) -> str:
        """
        Prepara o comando para ser executado de forma segura e compatível com GNOME.
        
        Melhor solução: Usar /bin/sh -c "COMANDO"
        1. /bin/sh é absoluto (EXIGÊNCIA do GNOME) e existe em 100% dos Linux.
        2. Permite rodar comandos do PATH (pkill, python, etc) sem sabermos onde estão.
        3. Aceita argumentos e pipes se necessário.
        """
        if not command:
            return ""
            
        # Evitar re-envolver se já estiver envolvido (Idempotência)
        if command.startswith('/bin/sh') or command.startswith('/usr/bin/env'):
            return command
            
        # Se já for absoluto e não usar sh/env, confiamos
        # mas note que pkill -9 não é absoluto.
        # Mas como não podemos checar (estamos no docker), sh -c é mais seguro pois o "sh" existe!
        
        # Escapar aspas duplas internas para não quebrar o -c "..."
        safe_command = command.replace('"', '\\"')
        
        return f'/bin/sh -c "{safe_command}"'

    def remove_shortcut(self, file_path: str) -> bool:
        """
        Remove um arquivo .desktop
        
        Args:
            file_path: Caminho completo do arquivo
            
        Returns:
            True se removido com sucesso, False caso contrário
        """
        try:
            path = Path(file_path)
            if path.exists() and path.is_file():
                path.unlink()
                return True
            return False
        except Exception as e:
            print(f"Erro ao remover shortcut: {e}")
            return False
