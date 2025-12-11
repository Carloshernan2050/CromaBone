"""Página principal de descarga en Flet"""
import asyncio
import os
from typing import Optional
import flet as ft
from controllers.download_controller import DownloadController
from models.download_model import DownloadModel


class DownloadPage:
    """Página principal de descarga (Single Responsibility)"""
    
    def __init__(self, controller: DownloadController, page: Optional[ft.Page] = None):
        self.controller = controller
        self.controller.set_on_model_changed(self.on_model_changed)
        self.page = page
        
        # Variables para formatos
        self.selected_audio_format = "mp3"
        self.selected_video_format = "mp4"
        
        # Referencias a widgets para actualización
        self.url_input: Optional[ft.TextField] = None
        self.status_text: Optional[ft.Text] = None
        self.progress_bar: Optional[ft.ProgressBar] = None
        self.progress_container: Optional[ft.Container] = None
    
    def _get_logo_path(self) -> Optional[str]:
        """Obtiene la ruta del logo"""
        try:
            current_dir = os.path.dirname(os.path.abspath(__file__))
            logo_path = os.path.join(
                current_dir, '..', '..', 'resources', 'logo-transparente.png'
            )
            return os.path.abspath(logo_path) if os.path.exists(os.path.abspath(logo_path)) else None
        except Exception:
            return None
    
    def build(self) -> ft.Container:
        """Construye la interfaz de usuario"""
        logo_path = self._get_logo_path()
        
        # Función para cambiar el tema
        def toggle_theme_click(e):
            if self.page:
                current_mode = self.page.theme_mode
                if current_mode == ft.ThemeMode.LIGHT:
                    # Cambiar a modo oscuro
                    self.page.theme_mode = ft.ThemeMode.DARK
                else:
                    # Cambiar a modo claro
                    self.page.theme_mode = ft.ThemeMode.LIGHT
                self.page.update()
        
        # Determinar qué icono mostrar según el tema actual
        current_theme = self.page.theme_mode if self.page else ft.ThemeMode.LIGHT
        theme_icon = ft.Icons.DARK_MODE if current_theme == ft.ThemeMode.LIGHT else ft.Icons.LIGHT_MODE
        theme_tooltip = "Cambiar a modo oscuro" if current_theme == ft.ThemeMode.LIGHT else "Cambiar a modo claro"
        
        # Botón para cambiar tema
        theme_btn = ft.IconButton(
            icon=theme_icon,
            tooltip=theme_tooltip,
            on_click=toggle_theme_click,
        )
        
        # Título con logo y botón de tema
        title_row = ft.Row(
            [
                ft.Row(
                    [
                        ft.Text(
                            "CromaBone",
                            size=32,
                            weight=ft.FontWeight.BOLD,
                        ),
                        ft.Image(
                            src=logo_path,
                            width=50,
                            height=50,
                            fit=ft.ImageFit.CONTAIN,
                        ) if logo_path else None,
                    ],
                    spacing=10,
                ),
                theme_btn,  # Botón de tema en la esquina derecha
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            spacing=10,
        )
        # Filtrar None del row interno
        title_row.controls[0].controls = [c for c in title_row.controls[0].controls if c is not None]
        
        # Campo de URL
        self.url_input = ft.TextField(
            label="URL del video/música",
            hint_text="Pega el enlace aquí",
            on_change=self.on_url_changed,
            on_submit=self.on_url_submit,
            expand=True,
        )
        
        # Botón pegar
        paste_btn = ft.ElevatedButton(
            "📋 Pegar desde portapapeles",
            on_click=self.paste_from_clipboard,
            icon=ft.Icons.PASTE,
        )
        
        # Sección de Audio
        audio_format_dropdown = ft.Dropdown(
            value="mp3",
            options=[
                ft.dropdown.Option("mp3"),
                ft.dropdown.Option("m4a"),
                ft.dropdown.Option("opus"),
                ft.dropdown.Option("wav"),
                ft.dropdown.Option("flac"),
            ],
            on_change=self.on_audio_format_changed,
            width=150,
        )
        
        audio_btn = ft.ElevatedButton(
            "Descargar",
            on_click=self.start_download_audio,
            bgcolor=ft.Colors.PURPLE_400,
            color=ft.Colors.WHITE,
            icon=ft.Icons.DOWNLOAD,
        )
        
        audio_section = ft.Column(
            [
                ft.Text("🎵 Descargar Audio:", size=14, weight=ft.FontWeight.BOLD),
                ft.Row(
                    [audio_btn, audio_format_dropdown],
                    spacing=10,
                ),
            ],
            spacing=5,
        )
        
        # Sección de Video
        video_format_dropdown = ft.Dropdown(
            value="mp4",
            options=[
                ft.dropdown.Option("mp4"),
                ft.dropdown.Option("webm"),
                ft.dropdown.Option("mkv"),
                ft.dropdown.Option("avi"),
            ],
            on_change=self.on_video_format_changed,
            width=150,
        )
        
        video_btn = ft.ElevatedButton(
            "Descargar",
            on_click=self.start_download_video,
            bgcolor=ft.Colors.BLUE_400,
            color=ft.Colors.WHITE,
            icon=ft.Icons.VIDEO_LIBRARY,
        )
        
        video_section = ft.Column(
            [
                ft.Text("🎬 Descargar Video:", size=14, weight=ft.FontWeight.BOLD),
                ft.Row(
                    [video_btn, video_format_dropdown],
                    spacing=10,
                ),
            ],
            spacing=5,
        )
        
        # Barra de progreso (oculta inicialmente)
        self.progress_bar = ft.ProgressBar(
            value=0,
            width=400,
            visible=False,
        )
        self.progress_container = ft.Container(
            content=self.progress_bar,
            visible=False,
        )
        
        # Label de estado
        self.status_text = ft.Text(
            "",
            size=12,
            color=ft.Colors.GREY,
        )
        
        # Layout principal
        main_column = ft.Column(
            [
                title_row,
                ft.Divider(),
                self.url_input,
                paste_btn,
                ft.Divider(),
                audio_section,
                video_section,
                self.progress_container,
                self.status_text,
            ],
            spacing=15,
            scroll=ft.ScrollMode.AUTO,
            expand=True,
        )
        
        return ft.Container(
            content=main_column,
            padding=20,
            expand=True,
        )
    
    def on_url_changed(self, e):
        """Callback cuando cambia la URL"""
        self.controller.update_url(e.control.value)
    
    def on_url_submit(self, e):
        """Callback cuando se presiona Enter en el campo URL"""
        self.controller.update_url(self.url_input.value)
    
    async def paste_from_clipboard(self, e):
        """Pega desde el portapapeles"""
        try:
            # Flet accede al portapapeles a través de la página
            page = e.control.page
            if page:
                clipboard_text = await page.get_clipboard_async()
                if clipboard_text and clipboard_text.strip():
                    self.url_input.value = clipboard_text.strip()
                    self.url_input.update()
                    self.controller.update_url(clipboard_text.strip())
        except Exception as ex:
            if self.status_text:
                self.status_text.value = f'Error al pegar: {str(ex)}'
                self.status_text.color = ft.Colors.RED
                self.status_text.update()
    
    def on_audio_format_changed(self, e):
        """Callback cuando cambia el formato de audio"""
        self.selected_audio_format = e.control.value
    
    def on_video_format_changed(self, e):
        """Callback cuando cambia el formato de video"""
        self.selected_video_format = e.control.value
    
    def start_download_audio(self, e):
        """Inicia la descarga de audio"""
        format_selected = self.selected_audio_format
        if self.page:
            async def download_wrapper():
                await self._start_download_async(
                    lambda: self.controller.download_audio(format_selected)
                )
            self.page.run_task(download_wrapper)
    
    def start_download_video(self, e):
        """Inicia la descarga de video"""
        format_selected = self.selected_video_format
        if self.page:
            async def download_wrapper():
                await self._start_download_async(
                    lambda: self.controller.download_video(format_selected)
                )
            self.page.run_task(download_wrapper)
    
    async def _start_download_async(self, download_func):
        """Ejecuta la descarga de forma asíncrona"""
        try:
            result = download_func()
            if asyncio.iscoroutine(result):
                await result
        except Exception as ex:
            if self.page:
                await self.show_error(f'Error: {str(ex)}')
    
    def on_model_changed(self, model: DownloadModel):
        """Callback cuando el modelo cambia"""
        # Actualizar UI de forma asíncrona usando Flet
        if self.page:
            async def update_wrapper():
                await self.update_ui_async(model)
            self.page.run_task(update_wrapper)
    
    async def update_ui_async(self, model: DownloadModel):
        """Actualiza la UI según el modelo"""
        # Actualizar estado
        if model.message:
            self.status_text.value = model.message
        
        # Actualizar color según estado
        if model.has_error:
            self.status_text.color = ft.Colors.RED
        elif model.is_completed:
            self.status_text.color = ft.Colors.GREEN
        else:
            self.status_text.color = ft.Colors.GREY
        
        # Mostrar/ocultar barra de progreso
        if model.is_downloading:
            if self.progress_container:
                self.progress_container.visible = True
                if self.progress_bar:
                    if model.progress is not None:
                        self.progress_bar.value = model.progress / 100.0
                    else:
                        self.progress_bar.value = None  # Indeterminado
                    self.progress_bar.visible = True
        elif model.is_completed:
            if self.progress_bar:
                self.progress_bar.value = 1.0
            # Ocultar después de 2 segundos
            await asyncio.sleep(2.0)
            if self.progress_container:
                self.progress_container.visible = False
            await self.show_success_dialog(model.message, model.file_path)
        else:
            if self.progress_container:
                self.progress_container.visible = False
            if self.progress_bar:
                self.progress_bar.value = 0
        
        # Actualizar widgets
        if self.status_text:
            self.status_text.update()
        if self.progress_container:
            self.progress_container.update()
    
    async def show_success_dialog(self, message: str, file_path: Optional[str]):
        """Muestra mensaje de éxito"""
        full_message = f"{message}\n\nUbicación: {file_path}" if file_path else message
        
        # Mostrar diálogo si tenemos acceso a la página
        if self.page:
            def close_dialog(e):
                self.page.close_dialog()
            
            dialog = ft.AlertDialog(
                title=ft.Text("¡Descarga completada!"),
                content=ft.Text(full_message),
                actions=[
                    ft.TextButton("OK", on_click=close_dialog),
                ],
            )
            self.page.show_dialog(dialog)
        else:
            # Fallback: actualizar texto de estado
            if self.status_text:
                self.status_text.value = full_message
                self.status_text.color = ft.Colors.GREEN
                self.status_text.update()
    
    async def show_error(self, message: str):
        """Muestra mensaje de error"""
        if self.page:
            def close_dialog(e):
                self.page.close_dialog()
            
            dialog = ft.AlertDialog(
                title=ft.Text("Error"),
                content=ft.Text(message),
                actions=[
                    ft.TextButton("OK", on_click=close_dialog),
                ],
            )
            self.page.show_dialog(dialog)
        else:
            # Fallback: actualizar texto de estado
            if self.status_text:
                self.status_text.value = message
                self.status_text.color = ft.Colors.RED
                self.status_text.update()

