"""Aplicación principal de Kivy con ScreenManager"""
import asyncio
import threading
from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, FadeTransition
from kivy.core.window import Window
from kivy.clock import Clock
from typing import Optional
from controllers.download_controller import DownloadController
from views.screens.splash_screen import SplashScreen
from views.screens.download_screen import DownloadScreen


class CromaBoneApp(App):
    """Aplicación principal de Kivy (Single Responsibility)"""
    
    def __init__(self, download_controller: DownloadController, **kwargs):
        super().__init__(**kwargs)
        self.download_controller = download_controller
        self.screen_manager: Optional[ScreenManager] = None
    
    def build(self):
        """Construye la interfaz de la aplicación"""
        # Configurar tamaño de ventana
        Window.size = (600, 700)
        Window.minimum_width = 500
        Window.minimum_height = 600
        
        # Crear ScreenManager con transición
        self.screen_manager = ScreenManager(transition=FadeTransition(duration=0.3))
        
        # Crear y agregar pantallas
        splash_screen = SplashScreen(
            name='splash',
            on_complete=self.on_splash_complete
        )
        
        download_screen = DownloadScreen(
            name='download',
            controller=self.download_controller
        )
        
        self.screen_manager.add_widget(splash_screen)
        self.screen_manager.add_widget(download_screen)
        
        # Mostrar splash primero
        self.screen_manager.current = 'splash'
        
        return self.screen_manager
    
    def on_splash_complete(self):
        """Callback cuando el splash termina"""
        if self.screen_manager:
            self.screen_manager.current = 'download'
    
    def navigate_to(self, screen_name: str):
        """Navega a una pantalla específica"""
        if self.screen_manager and screen_name in self.screen_manager.screen_names:
            self.screen_manager.current = screen_name

