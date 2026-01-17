"""
Gerenciador de ícones e aplicações instaladas
"""
from pathlib import Path
from typing import List, Dict, Optional
from configparser import ConfigParser

class IconManager:
    """Gerencia a busca de ícones de aplicações instaladas"""
    
    def __init__(self):
        # Diretórios comuns de arquivos .desktop no Linux
        self.app_dirs = [
            Path('/usr/share/applications'),
            Path('/usr/local/share/applications'),
            # Path.home() / '.local/share/applications' # Não acessível no docker facilmente sem mount específico
        ]
        
    def list_installed_apps(self) -> List[Dict[str, str]]:
        """
        Lista aplicações instaladas que possuem ícone
        Returns:
            Lista de dicts com {'name': 'Nome App', 'icon': 'nome-icone'}
        """
        apps = []
        seen_names = set()
        
        for app_dir in self.app_dirs:
            if not app_dir.exists():
                continue
                
            for file_path in app_dir.glob('**/*.desktop'):
                try:
                    app_info = self._read_app_info(file_path)
                    if app_info and app_info['icon'] and app_info['name'] not in seen_names:
                        apps.append(app_info)
                        seen_names.add(app_info['name'])
                except Exception:
                    continue
                    
        # Ordenar por nome
        return sorted(apps, key=lambda x: x['name'].lower())
    
    def _read_app_info(self, file_path: Path) -> Optional[Dict[str, str]]:
        try:
            parser = ConfigParser(interpolation=None)
            parser.read(file_path, encoding='utf-8')
            
            if 'Desktop Entry' not in parser:
                return None
            
            entry = parser['Desktop Entry']
            
            # Ignorar se NoDisplay=true
            if entry.get('NoDisplay', 'false').lower() == 'true':
                return None
                
            name = entry.get('Name')
            icon = entry.get('Icon')
            
            if name and icon:
                return {
                    'name': name,
                    'icon': icon,
                    'path': str(file_path)
                }
            return None
            
        except Exception:
            return None
