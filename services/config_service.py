"""Servicio para gestionar la configuración de la aplicación"""
import json
import os
from typing import Optional, Dict, Any
from pathlib import Path


class ConfigService:
    """Servicio para guardar y cargar configuraciones de la aplicación"""
    
    def __init__(self, config_file: Optional[str] = None):
        """
        Inicializa el servicio de configuración
        
        Args:
            config_file: Ruta al archivo de configuración. Si es None, usa el directorio del usuario.
        """
        if config_file is None:
            # Usar directorio de configuración del usuario
            config_dir = Path.home() / ".cromabone"
            config_dir.mkdir(exist_ok=True)
            self.config_file = config_dir / "config.json"
        else:
            self.config_file = Path(config_file)
        
        # Valores por defecto
        self.default_config = {
            "theme_mode": "light",  # "light" o "dark"
            "sidebar_width": 200,
            "sidebar_visible": True,
        }
    
    def load_config(self) -> Dict[str, Any]:
        """
        Carga la configuración desde el archivo
        
        Returns:
            Diccionario con la configuración cargada o valores por defecto
        """
        try:
            if self.config_file.exists():
                # Verificar que el archivo no esté vacío
                if self.config_file.stat().st_size == 0:
                    # Archivo vacío, crear uno nuevo con valores por defecto
                    self.save_config(self.default_config.copy())
                    return self.default_config.copy()
                
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    content = f.read().strip()
                    # Si el archivo está vacío o solo tiene espacios
                    if not content:
                        self.save_config(self.default_config.copy())
                        return self.default_config.copy()
                    
                    config = json.loads(content)
                    # Combinar con valores por defecto para asegurar que todas las claves existan
                    merged_config = {**self.default_config, **config}
                    return merged_config
        except json.JSONDecodeError as e:
            # Archivo corrupto, recrearlo con valores por defecto
            print(f"Archivo de configuración corrupto, recreando con valores por defecto: {e}")
            try:
                self.save_config(self.default_config.copy())
            except Exception:
                pass
            return self.default_config.copy()
        except (IOError, OSError) as e:
            # Error de lectura, usar valores por defecto
            print(f"Error leyendo configuración: {e}")
        
        # Retornar valores por defecto si hay error
        return self.default_config.copy()
    
    def save_config(self, config: Dict[str, Any]) -> bool:
        """
        Guarda la configuración en el archivo
        
        Args:
            config: Diccionario con la configuración a guardar
            
        Returns:
            True si se guardó correctamente, False en caso contrario
        """
        try:
            # Asegurar que el directorio existe
            self.config_file.parent.mkdir(parents=True, exist_ok=True)
            
            # Combinar con valores por defecto
            merged_config = {**self.default_config, **config}
            
            # Guardar en archivo
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(merged_config, f, indent=2, ensure_ascii=False)
            
            return True
        except (IOError, OSError) as e:
            print(f"Error guardando configuración: {e}")
            return False
    
    def get_theme_mode(self) -> str:
        """Obtiene el modo de tema guardado"""
        config = self.load_config()
        return config.get("theme_mode", "light")
    
    def set_theme_mode(self, theme_mode: str) -> bool:
        """
        Guarda el modo de tema
        
        Args:
            theme_mode: "light" o "dark"
        """
        config = self.load_config()
        config["theme_mode"] = theme_mode
        return self.save_config(config)
    
    def get_sidebar_width(self) -> int:
        """Obtiene el ancho de la sidebar guardado"""
        config = self.load_config()
        return config.get("sidebar_width", 200)
    
    def set_sidebar_width(self, width: int) -> bool:
        """Guarda el ancho de la sidebar"""
        config = self.load_config()
        config["sidebar_width"] = width
        return self.save_config(config)
    
    def get_sidebar_visible(self) -> bool:
        """Obtiene si la sidebar está visible"""
        config = self.load_config()
        return config.get("sidebar_visible", True)
    
    def set_sidebar_visible(self, visible: bool) -> bool:
        """Guarda si la sidebar está visible"""
        config = self.load_config()
        config["sidebar_visible"] = visible
        return self.save_config(config)

