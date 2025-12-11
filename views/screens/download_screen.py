"""Pantalla principal de descarga en Kivy"""
import asyncio
import threading
import os
from typing import Optional
from kivy.uix.screen import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.spinner import Spinner
from kivy.uix.progressbar import ProgressBar
from kivy.uix.image import Image
from kivy.uix.popup import Popup
from kivy.properties import StringProperty, NumericProperty
from kivy.clock import Clock
from kivy.core.clipboard import Clipboard
from controllers.download_controller import DownloadController
from models.download_model import DownloadModel


class DownloadScreen(Screen):
    """Pantalla principal de descarga (Single Responsibility)"""
    
    # Propiedades observables (Kivy Properties)
    url_text = StringProperty("")
    status_text = StringProperty("")
    status_color = StringProperty("gray")
    progress_value = NumericProperty(0.0)
    show_progress = StringProperty("False")  # String porque Kivy no tiene BooleanProperty directo
    
    def __init__(self, controller: DownloadController, **kwargs):
        super().__init__(**kwargs)
        self.controller = controller
        self.controller.set_on_model_changed(self.on_model_changed)
        
        # Variables para formatos
        self.selected_audio_format = "mp3"
        self.selected_video_format = "mp4"
        
        # Variables para UI
        self.logo_image_widget = None
        self.progress_bar = None
        
        self._build_ui()
    
    def _build_ui(self):
        """Construye la interfaz de usuario"""
        # Layout principal con scroll
        from kivy.uix.scrollview import ScrollView
        from kivy.uix.anchorlayout import AnchorLayout
        
        main_scroll = ScrollView()
        main_layout = BoxLayout(
            orientation='vertical',
            padding=20,
            spacing=15,
            size_hint_y=None
        )
        main_layout.bind(minimum_height=main_layout.setter('height'))
        
        # Título con logo
        title_layout = BoxLayout(
            orientation='horizontal',
            size_hint_y=None,
            height=60,
            spacing=10
        )
        
        title_label = Label(
            text="CromaBone",
            font_size=32,
            bold=True,
            size_hint_x=0.7
        )
        title_layout.add_widget(title_label)
        
        # Logo pequeño
        logo_path = self._get_logo_path()
        if logo_path and os.path.exists(logo_path):
            try:
                self.logo_image_widget = Image(
                    source=logo_path,
                    size_hint_x=0.3,
                    allow_stretch=True,
                    keep_ratio=True
                )
                title_layout.add_widget(self.logo_image_widget)
            except Exception:
                pass
        
        main_layout.add_widget(title_layout)
        
        # Campo de URL
        url_label = Label(
            text="URL del video/música:",
            font_size=14,
            size_hint_y=None,
            height=30,
            halign='left'
        )
        url_label.bind(text_size=url_label.setter('size'))
        main_layout.add_widget(url_label)
        
        self.url_input = TextInput(
            text=self.url_text,
            multiline=False,
            size_hint_y=None,
            height=40,
            font_size=12,
            hint_text="Pega el enlace aquí"
        )
        self.url_input.bind(text=self.on_url_changed)
        self.url_input.bind(on_text_validate=self.on_url_enter)
        main_layout.add_widget(self.url_input)
        
        # Botón pegar
        paste_btn = Button(
            text="📋 Pegar desde portapapeles",
            size_hint_y=None,
            height=35,
            font_size=12
        )
        paste_btn.bind(on_press=self.paste_from_clipboard)
        main_layout.add_widget(paste_btn)
        
        # Sección de Audio
        audio_label = Label(
            text="🎵 Descargar Audio:",
            font_size=14,
            bold=True,
            size_hint_y=None,
            height=30,
            halign='left'
        )
        audio_label.bind(text_size=audio_label.setter('size'))
        main_layout.add_widget(audio_label)
        
        audio_layout = BoxLayout(
            orientation='horizontal',
            size_hint_y=None,
            height=40,
            spacing=10
        )
        
        audio_btn = Button(
            text="Descargar",
            size_hint_x=0.4,
            font_size=13,
            bold=True,
            background_color=(0.608, 0.349, 0.675, 1)  # Color morado similar
        )
        audio_btn.bind(on_press=self.start_download_audio)
        audio_layout.add_widget(audio_btn)
        
        self.audio_format_spinner = Spinner(
            text="mp3",
            values=["mp3", "m4a", "opus", "wav", "flac"],
            size_hint_x=0.6,
            font_size=12
        )
        self.audio_format_spinner.bind(text=self.on_audio_format_changed)
        audio_layout.add_widget(self.audio_format_spinner)
        
        main_layout.add_widget(audio_layout)
        
        # Sección de Video
        video_label = Label(
            text="🎬 Descargar Video:",
            font_size=14,
            bold=True,
            size_hint_y=None,
            height=30,
            halign='left'
        )
        video_label.bind(text_size=video_label.setter('size'))
        main_layout.add_widget(video_label)
        
        video_layout = BoxLayout(
            orientation='horizontal',
            size_hint_y=None,
            height=40,
            spacing=10
        )
        
        video_btn = Button(
            text="Descargar",
            size_hint_x=0.4,
            font_size=13,
            bold=True,
            background_color=(0.204, 0.502, 0.725, 1)  # Color azul similar
        )
        video_btn.bind(on_press=self.start_download_video)
        video_layout.add_widget(video_btn)
        
        self.video_format_spinner = Spinner(
            text="mp4",
            values=["mp4", "webm", "mkv", "avi"],
            size_hint_x=0.6,
            font_size=12
        )
        self.video_format_spinner.bind(text=self.on_video_format_changed)
        video_layout.add_widget(self.video_format_spinner)
        
        main_layout.add_widget(video_layout)
        
        # Barra de progreso (oculta inicialmente)
        self.progress_bar = ProgressBar(
            max=100,
            value=0,
            size_hint_y=None,
            height=20
        )
        self.progress_bar.opacity = 0  # Oculto inicialmente
        main_layout.add_widget(self.progress_bar)
        
        # Label de estado
        self.status_label = Label(
            text=self.status_text,
            font_size=12,
            size_hint_y=None,
            height=50,
            text_size=(None, None),
            halign='left',
            valign='top'
        )
        self.status_label.bind(text_size=self.status_label.setter('size'))
        main_layout.add_widget(self.status_label)
        
        # Agregar layout al scroll
        main_scroll.add_widget(main_layout)
        self.add_widget(main_scroll)
    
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
    
    def on_url_changed(self, instance, value):
        """Callback cuando cambia la URL"""
        self.url_text = value
        self.controller.update_url(value)
    
    def on_url_enter(self, instance):
        """Callback cuando se presiona Enter en el campo URL"""
        self.controller.update_url(self.url_text)
    
    def paste_from_clipboard(self, instance):
        """Pega desde el portapapeles"""
        try:
            clipboard_text = Clipboard.paste()
            if clipboard_text and clipboard_text.strip():
                self.url_input.text = clipboard_text.strip()
                self.controller.update_url(clipboard_text.strip())
        except Exception as e:
            self.show_error(f'Error al pegar: {str(e)}')
    
    def on_audio_format_changed(self, spinner, text):
        """Callback cuando cambia el formato de audio"""
        self.selected_audio_format = text
    
    def on_video_format_changed(self, spinner, text):
        """Callback cuando cambia el formato de video"""
        self.selected_video_format = text
    
    def start_download_audio(self, instance):
        """Inicia la descarga de audio"""
        format_selected = self.selected_audio_format
        self._start_download(lambda: self.controller.download_audio(format_selected))
    
    def start_download_video(self, instance):
        """Inicia la descarga de video"""
        format_selected = self.selected_video_format
        self._start_download(lambda: self.controller.download_video(format_selected))
    
    def _start_download(self, download_func):
        """Ejecuta la descarga en un hilo separado"""
        def run_download():
            try:
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                loop.run_until_complete(download_func())
            except Exception as e:
                Clock.schedule_once(lambda dt: self.show_error(f'Error: {str(e)}'), 0)
        
        thread = threading.Thread(target=run_download, daemon=True)
        thread.start()
    
    def on_model_changed(self, model: DownloadModel):
        """Callback cuando el modelo cambia (se ejecuta desde otro hilo)"""
        # Usar Clock para actualizar UI en el hilo principal
        Clock.schedule_once(lambda dt: self.update_ui(model), 0)
    
    def update_ui(self, model: DownloadModel):
        """Actualiza la UI según el modelo"""
        # Actualizar estado
        if model.message:
            self.status_text = model.message
        
        # Actualizar color según estado
        if model.has_error:
            self.status_color = "red"
        elif model.is_completed:
            self.status_color = "green"
        else:
            self.status_color = "gray"
        
        # Actualizar label de estado
        if self.status_label:
            self.status_label.color = self._get_color_from_string(self.status_color)
        
        # Mostrar/ocultar barra de progreso
        if model.is_downloading:
            if self.progress_bar:
                self.progress_bar.opacity = 1
                if model.progress is not None:
                    self.progress_bar.value = model.progress
                else:
                    # Animación indefinida
                    self.progress_bar.value = 50
        elif model.is_completed:
            if self.progress_bar:
                self.progress_bar.value = 100
                # Ocultar después de 2 segundos
                Clock.schedule_once(lambda dt: self._hide_progress(), 2.0)
            self.show_success_dialog(model.message, model.file_path)
        else:
            if self.progress_bar:
                self.progress_bar.opacity = 0
                self.progress_bar.value = 0
    
    def _hide_progress(self):
        """Oculta la barra de progreso"""
        if self.progress_bar:
            self.progress_bar.opacity = 0
    
    def _get_color_from_string(self, color_name: str) -> tuple:
        """Convierte nombre de color a tupla RGB"""
        color_map = {
            "red": (1, 0, 0, 1),
            "green": (0, 0.8, 0, 1),
            "gray": (0.5, 0.5, 0.5, 1),
            "blue": (0, 0, 1, 1)
        }
        return color_map.get(color_name, (0.5, 0.5, 0.5, 1))
    
    def show_success_dialog(self, message: str, file_path: Optional[str]):
        """Muestra mensaje de éxito"""
        content = BoxLayout(orientation='vertical', padding=10, spacing=10)
        
        msg_label = Label(
            text=f"{message}\n\nUbicación: {file_path}" if file_path else message,
            text_size=(400, None),
            halign='left',
            valign='top'
        )
        msg_label.bind(text_size=msg_label.setter('size'))
        content.add_widget(msg_label)
        
        close_btn = Button(text="OK", size_hint_y=None, height=40)
        
        popup = Popup(
            title="¡Descarga completada!",
            content=content,
            size_hint=(0.8, 0.4),
            auto_dismiss=False
        )
        
        close_btn.bind(on_press=popup.dismiss)
        content.add_widget(close_btn)
        
        popup.open()
    
    def show_error(self, message: str):
        """Muestra mensaje de error"""
        content = BoxLayout(orientation='vertical', padding=10, spacing=10)
        
        msg_label = Label(
            text=message,
            text_size=(400, None),
            halign='left',
            valign='top'
        )
        msg_label.bind(text_size=msg_label.setter('size'))
        content.add_widget(msg_label)
        
        close_btn = Button(text="OK", size_hint_y=None, height=40)
        
        popup = Popup(
            title="Error",
            content=content,
            size_hint=(0.8, 0.4),
            auto_dismiss=False
        )
        
        close_btn.bind(on_press=popup.dismiss)
        content.add_widget(close_btn)
        
        popup.open()
    
    def on_enter(self):
        """Se llama cuando la pantalla entra"""
        pass
    
    def on_leave(self):
        """Se llama cuando la pantalla sale"""
        pass

