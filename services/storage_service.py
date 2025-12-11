import os
import platform
from pathlib import Path
from typing import Optional
from services.interfaces.i_storage_service import IStorageService
from utils.constants import AppConstants


class StorageService(IStorageService):
    async def get_download_directory(self) -> Optional[str]:
        """Obtiene el directorio de descargas según la plataforma"""
        try:
            system = platform.system()
            
            if system == 'Android':
                download_path = AppConstants.ANDROID_DOWNLOAD_PATH
            elif system == 'Linux':
                download_path = os.path.join(
                    os.path.expanduser('~'), 'Downloads'
                )
            elif system == 'Windows':
                download_path = os.path.join(
                    os.path.expanduser('~'), 'Downloads'
                )
            elif system == 'Darwin':  # macOS
                download_path = os.path.join(
                    os.path.expanduser('~'), 'Downloads'
                )
            else:
                download_path = os.path.join(
                    os.path.expanduser('~'), 'Downloads'
                )
            
            # Crear directorio si no existe
            Path(download_path).mkdir(parents=True, exist_ok=True)
            
            return download_path
        except Exception as e:
            print(f"Error obteniendo directorio: {e}")
            return None
    
    async def is_directory_accessible(self, path: str) -> bool:
        """Verifica si el directorio es accesible"""
        try:
            return os.path.exists(path) and os.path.isdir(path)
        except Exception:
            return False

