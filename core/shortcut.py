"""
Modelo de dados para representar um shortcut (.desktop)
"""
from dataclasses import dataclass
from typing import Optional


@dataclass
class Shortcut:
    """Representa um arquivo .desktop"""
    name: str
    type: str  # 'Application' ou 'Link'
    exec_command: Optional[str] = None  # Para Type=Application
    url: Optional[str] = None  # Para Type=Link
    icon: Optional[str] = None
    file_path: Optional[str] = None  # Caminho completo do arquivo .desktop
    
    def __str__(self):
        if self.type == 'Link':
            return f"{self.name} (URL: {self.url})"
        else:
            return f"{self.name} (Comando: {self.exec_command})"
