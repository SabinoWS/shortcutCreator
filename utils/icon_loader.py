"""
Carregador de ícones do sistema
"""
import os
from pathlib import Path
from typing import Optional
import tkinter as tk
from PIL import Image, ImageTk, ImageDraw

class IconLoader:
    """Carrega e processa ícones do sistema"""
    
    def __init__(self):
        # Cache de imagens para não serem coletadas pelo GC
        self._image_cache = {}
        self._default_icon = self._create_default_icon()
        
        # Locais comuns de ícones
        self.icon_dirs = [
            # Prioridade para ícones de apps
            Path('/usr/share/icons/hicolor/48x48/apps'),
            Path('/usr/share/icons/hicolor/32x32/apps'),
            Path('/usr/share/icons/hicolor/24x24/apps'),
            Path('/usr/share/icons/hicolor/16x16/apps'),
            Path('/usr/share/pixmaps'),
            # Genéricos / Yaru (Ubuntu)
            Path('/usr/share/icons/Yaru/48x48/apps'),
            Path('/usr/share/icons/Yaru/32x32/apps'),
            Path('/usr/share/icons/Yaru/24x24/apps'),
            Path('/usr/share/icons/Yaru/16x16/apps'),
        ]

    def _create_default_icon(self) -> ImageTk.PhotoImage:
        """Cria um ícone padrão (documento cinza)"""
        size = (24, 24)
        img = Image.new('RGBA', size, (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        
        # Desenha um "documento" simples
        draw.rectangle([4, 2, 20, 22], fill='#DDDDDD', outline='#999999')
        # Dobra da página
        draw.polygon([(14, 2), (20, 8), (20, 2)], fill='white', outline='#999999')
        
        return ImageTk.PhotoImage(img)

    def load_icon(self, icon_name: str, size: tuple = (24, 24)) -> Optional[ImageTk.PhotoImage]:
        """
        Carrega um ícone pelo nome ou caminho. Retorna ícone padrão se falhar.
        """
        if not icon_name:
            return self._default_icon
            
        cache_key = f"{icon_name}_{size}"
        if cache_key in self._image_cache:
            return self._image_cache[cache_key]
            
        image_path = self._resolve_icon_path(icon_name)
        
        if image_path:
            try:
                # Abrir e redimensionar
                img = Image.open(image_path)
                img = img.resize(size, Image.Resampling.LANCZOS)
                photo = ImageTk.PhotoImage(img)
                
                self._image_cache[cache_key] = photo
                return photo
            except Exception as e:
                print(f"Erro ao carregar imagem {image_path}: {e}")
                # Fallback to default
        
        return self._default_icon

    def _resolve_icon_path(self, icon_name: str) -> Optional[Path]:
        """Tenta encontrar o arquivo de imagem para o ícone"""
        
        # 1. Se for caminho absoluto
        path = Path(icon_name)
        if path.is_absolute() and path.exists():
            return path
            
        # 2. Busca nos diretórios do sistema (apenas PNG por enquanto)
        extensions = ['.png', '.jpg', '.jpeg', '.xpm', '.ico']
        
        for base_dir in self.icon_dirs:
            if not base_dir.exists():
                continue
                
            for ext in extensions:
                # Tenta nome exato + ext
                try_path = base_dir / f"{icon_name}{ext}"
                if try_path.exists():
                    return try_path
        
        # 3. Busca recursiva (mais lenta, último caso)
        # Limitado a /usr/share/pixmaps para não demorar demais
        pixmaps = Path('/usr/share/pixmaps')
        if pixmaps.exists():
            for ext in extensions:
                found = list(pixmaps.glob(f"**/{icon_name}{ext}"))
                if found:
                    return found[0]
                    
        return None
