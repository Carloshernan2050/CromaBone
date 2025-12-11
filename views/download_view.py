import asyncio
from typing import Optional
from kivymd.app import MDApp
from kivymd.uix.screen import MDScreen
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.textfield import MDTextField
from kivymd.uix.button import MDRaisedButton
from kivymd.uix.label import MDLabel
from kivymd.uix.dialog import MDDialog
from kivymd.uix.progressbar import MDProgressBar
from kivy.clock import Clock
from kivy.core.clipboard import Clipboard
from controllers.download_controller import DownloadController
from models.download_model import DownloadModel


class DownloadView(MDScreen):
    def __init__(self, controller: DownloadController, **kwargs):
        super().__init__(**kwargs)
        self.controller = controller
        self.controller.set_on_model_changed(self.on_model_changed)
        self.url_field = None
        self.status_label = None
        self.progress_bar = None
        self.build_ui()
    
    def build_ui(self):
        """Construye la interfaz de usuario"""
        layout = MDBoxLayout(
            orientation='vertical',
            padding='20dp',
            spacing='20dp'
        )
        
        # Título
        title = MDLabel(
            text='CromaBone',
            halign='center',
            theme_text_color='Primary',
            font_style='H4'
        )
        layout.add_widget(title)
        
        # Campo de URL
        self.url_field = MDTextField(
            hint_text='Pega el enlace aquí',
            mode='outlined',
            icon_left='link',
            icon_right='content-paste',
            on_text_validate=self.on_url_changed
        )
        self.url_field.bind(text=self.on_url_changed)
        layout.add_widget(self.url_field)
        
        # Botón pegar
        paste_btn = MDRaisedButton(
            text='Pegar desde portapapeles',
            on_release=self.paste_from_clipboard
        )
        layout.add_widget(paste_btn)
        
        # Botón descargar audio
        audio_btn = MDRaisedButton(
            text='Descargar Audio (MP3)',
            icon='music',
            on_release=lambda x: self.start_download_audio()
        )
        layout.add_widget(audio_btn)
        
        # Botón descargar video
        video_btn = MDRaisedButton(
            text='Descargar Video (MP4)',
            icon='video',
            on_release=lambda x: self.start_download_video()
        )
        layout.add_widget(video_btn)
        
        # Barra de progreso
        self.progress_bar = MDProgressBar()
        self.progress_bar.opacity = 0
        layout.add_widget(self.progress_bar)
        
        # Label de estado
        self.status_label = MDLabel(
            text='',
            halign='center',
            theme_text_color='Secondary'
        )
        layout.add_widget(self.status_label)
        
        self.add_widget(layout)
    
    def on_url_changed(self, instance, value):
        """Callback cuando cambia la URL"""
        if hasattr(instance, 'text'):
            self.controller.update_url(instance.text)
        else:
            self.controller.update_url(value)
    
    def paste_from_clipboard(self, instance):
        """Pega desde el portapapeles"""
        try:
            clipboard = Clipboard()
            text = clipboard.paste()
            if text:
                self.url_field.text = text
                self.controller.update_url(text)
        except Exception as e:
            self.show_error(f'Error al pegar: {str(e)}')
    
    def start_download_audio(self):
        """Inicia la descarga de audio"""
        try:
            loop = asyncio.get_event_loop()
        except RuntimeError:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
        loop.create_task(self.controller.download_audio())
    
    def start_download_video(self):
        """Inicia la descarga de video"""
        try:
            loop = asyncio.get_event_loop()
        except RuntimeError:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
        loop.create_task(self.controller.download_video())
    
    def on_model_changed(self, model: DownloadModel):
        """Callback cuando el modelo cambia"""
        Clock.schedule_once(lambda dt: self.update_ui(model))
    
    def update_ui(self, model: DownloadModel):
        """Actualiza la UI según el modelo"""
        # Actualizar estado
        if model.message:
            self.status_label.text = model.message
            
            # Color según estado
            if model.has_error:
                self.status_label.theme_text_color = 'Error'
            elif model.is_completed:
                self.status_label.theme_text_color = 'Primary'
            else:
                self.status_label.theme_text_color = 'Secondary'
        
        # Mostrar/ocultar barra de progreso
        if model.is_downloading:
            self.progress_bar.opacity = 1
        else:
            self.progress_bar.opacity = 0
        
        # Mostrar diálogo de éxito
        if model.is_completed:
            self.show_success_dialog(model.message, model.file_path)
    
    def show_success_dialog(self, message: str, file_path: Optional[str]):
        """Muestra diálogo de éxito"""
        content = MDLabel(
            text=f'{message}\n\nUbicación: {file_path}' if file_path else message,
            halign='center'
        )
        
        dialog = MDDialog(
            title='¡Descarga completada!',
            text=message,
            buttons=[
                MDRaisedButton(
                    text='OK',
                    on_release=lambda x: dialog.dismiss()
                )
            ]
        )
        dialog.open()
    
    def show_error(self, message: str):
        """Muestra mensaje de error"""
        dialog = MDDialog(
            title='Error',
            text=message,
            buttons=[
                MDRaisedButton(
                    text='OK',
                    on_release=lambda x: dialog.dismiss()
                )
            ]
        )
        dialog.open()

