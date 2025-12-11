"""Aplicación principal de Flet con navegación entre páginas"""
import flet as ft
import asyncio
import os
from typing import Optional
from controllers.download_controller import DownloadController
from views.pages.splash_page import SplashPage
from views.pages.download_page import DownloadPage


class CromaBoneApp:
    """Aplicación principal de Flet (Single Responsibility)"""
    
    def __init__(self, download_controller: DownloadController):
        self.download_controller = download_controller
        self.page: Optional[ft.Page] = None
    
    def main(self, page: ft.Page):
        """Función principal de Flet (requerida por flet.app)"""
        self.page = page
        
        # Obtener ruta del logo para el icono de la ventana
        logo_path = self._get_logo_path()
        
        # Configurar página
        page.title = "CromaBone"
        page.window.width = 600
        page.window.height = 700
        page.window.min_width = 500
        page.window.min_height = 600
        page.window.resizable = True
        page.padding = 0
        
        # Configurar tema inicial (modo claro por defecto)
        page.theme_mode = ft.ThemeMode.LIGHT
        
        # Configurar icono de la ventana con el logo de la app
        if logo_path and os.path.exists(logo_path):
            # En Flet, el icono se configura a través de page.window
            try:
                # Intentar con window.icon
                page.window.icon = logo_path
            except (AttributeError, TypeError):
                # Si no funciona, intentar otras alternativas
                try:
                    # Algunas versiones de Flet usan window_icon directamente en page
                    if hasattr(page, 'window_icon'):
                        page.window_icon = logo_path
                except (AttributeError, TypeError):
                    pass
        
        # Mostrar splash primero
        self.show_splash()
    
    def _get_logo_path(self) -> Optional[str]:
        """Obtiene la ruta del logo (prefiere .ico para Windows, fallback a .png)"""
        try:
            current_dir = os.path.dirname(os.path.abspath(__file__))
            resources_dir = os.path.join(current_dir, '..', 'resources')
            
            # Intentar primero con .ico (mejor para Windows)
            ico_path = os.path.join(resources_dir, 'logo.ico')
            if os.path.exists(os.path.abspath(ico_path)):
                return os.path.abspath(ico_path)
            
            # Fallback a .png
            png_path = os.path.join(resources_dir, 'logo-transparente.png')
            if os.path.exists(os.path.abspath(png_path)):
                return os.path.abspath(png_path)
            
            return None
        except Exception:
            return None
    
    def show_splash(self):
        """Muestra la pantalla de splash"""
        splash = SplashPage(
            on_complete=self.on_splash_complete,
            page=self.page
        )
        self.page.clean()
        splash_container = splash.build()
        self.page.add(splash_container)
        self.page.update()
    
    def on_splash_complete(self):
        """Callback cuando el splash termina"""
        self.show_download()
    
    def show_download(self):
        """Muestra la pantalla de descarga"""
        download = DownloadPage(
            controller=self.download_controller,
            page=self.page
        )
        self.page.clean()
        download_container = download.build()
        self.page.add(download_container)
        self.page.update()
    
    def navigate_to(self, page_name: str):
        """Navega a una página específica"""
        if page_name == 'download':
            self.show_download()
        elif page_name == 'splash':
            self.show_splash()
    
    def run(self):
        """Ejecuta la aplicación"""
        # El error de flet-desktop es solo una advertencia, la app funciona sin él
        ft.app(target=self.main)

