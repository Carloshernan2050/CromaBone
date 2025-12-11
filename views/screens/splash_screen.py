"""Pantalla de splash (inicio) en Kivy"""
import os
from typing import Callable, Optional
from kivy.uix.screen import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.image import Image
from kivy.uix.label import Label
from kivy.clock import Clock
from kivy.properties import StringProperty
from kivy.core.text import LabelBase
from PIL import Image as PILImage


class SplashScreen(Screen):
    """Pantalla de inicio con logo (Single Responsibility)"""
    
    def __init__(self, on_complete: Optional[Callable] = None, **kwargs):
        super().__init__(**kwargs)
        self.on_complete_callback = on_complete
        self._build_ui()
        self._schedule_transition()
    
    def _build_ui(self):
        """Construye la interfaz del splash"""
        # Layout principal centrado
        main_layout = BoxLayout(
            orientation='vertical',
            padding=20,
            spacing=20
        )
        
        # Frame para centrar el logo
        center_layout = BoxLayout(
            orientation='vertical',
            size_hint=(1, 1)
        )
        
        # Cargar y mostrar logo
        logo_path = self._get_logo_path()
        if logo_path and os.path.exists(logo_path):
            try:
                logo_image = Image(
                    source=logo_path,
                    size_hint=(None, None),
                    size=(300, 300),
                    allow_stretch=True,
                    keep_ratio=True
                )
                center_layout.add_widget(logo_image)
            except Exception as e:
                print(f"Error cargando logo: {e}")
                # Fallback a texto
                label = Label(
                    text="CromaBone",
                    font_size=48,
                    bold=True
                )
                center_layout.add_widget(label)
        else:
            # Si no hay logo, mostrar texto
            label = Label(
                text="CromaBone",
                font_size=48,
                bold=True
            )
            center_layout.add_widget(label)
        
        main_layout.add_widget(center_layout)
        self.add_widget(main_layout)
    
    def _get_logo_path(self) -> Optional[str]:
        """Obtiene la ruta del logo"""
        try:
            current_dir = os.path.dirname(os.path.abspath(__file__))
            logo_path = os.path.join(
                current_dir, '..', '..', 'resources', 'logo-transparente.png'
            )
            return os.path.abspath(logo_path)
        except Exception:
            return None
    
    def _schedule_transition(self):
        """Programa la transición después de 2 segundos"""
        Clock.schedule_once(lambda dt: self._complete_splash(), 2.0)
    
    def _complete_splash(self):
        """Completa el splash y llama al callback"""
        if self.on_complete_callback:
            self.on_complete_callback()
    
    def on_enter(self):
        """Se llama cuando la pantalla entra"""
        pass
    
    def on_leave(self):
        """Se llama cuando la pantalla sale"""
        pass

