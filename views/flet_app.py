"""Aplicación principal de Flet con navegación entre páginas"""
import flet as ft
import asyncio
import os
from typing import Optional
from controllers.download_controller import DownloadController
from views.pages.splash_page import SplashPage
from views.pages.download_page import DownloadPage
from views.pages.history_page import HistoryPage
from services.database_service import DatabaseService
from services.config_service import ConfigService


class CromaBoneApp:
    """Aplicación principal de Flet (Single Responsibility)"""
    
    def __init__(self, download_controller: DownloadController, database_service: Optional[DatabaseService] = None):
        self.download_controller = download_controller
        self.database_service = database_service
        self.config_service = ConfigService()  # Servicio de configuración
        
        # Cargar configuración guardada
        config = self.config_service.load_config()
        theme_mode = config.get("theme_mode", "light")
        self.sidebar_width = config.get("sidebar_width", 200)
        self.sidebar_visible = config.get("sidebar_visible", True)
        self.saved_theme_mode = theme_mode  # Guardar para usar en main()
        
        self.page: Optional[ft.Page] = None
        self.sidebar: Optional[ft.NavigationRail] = None
        self.sidebar_toggle_btn: Optional[ft.IconButton] = None
        self.min_sidebar_width = 80  # Ancho mínimo
        self.max_sidebar_width = 400  # Ancho máximo
        self.current_page_index = 0  # 0 = download, 1 = history
        self.is_resizing = False  # Estado de redimensionamiento
        
        # Instancias persistentes de las páginas para mantener el estado
        self.download_page_instance: Optional[DownloadPage] = None
        self.history_page_instance: Optional[HistoryPage] = None
        self.content_container: Optional[ft.Container] = None
    
    def main(self, page: ft.Page):
        """Función principal de Flet (requerida por flet.app)"""
        self.page = page
        
        # Obtener ruta del logo para el icono de la ventana
        logo_path = self._get_logo_path()
        
        # Configurar página
        page.title = "CromaBone"
        page.window.width = 900  # Aumentar ancho para sidebar
        page.window.height = 700
        page.window.min_width = 700
        page.window.min_height = 600
        page.window.resizable = True
        page.padding = 0
        
        # Configurar tema inicial desde configuración guardada
        if self.saved_theme_mode == "dark":
            page.theme_mode = ft.ThemeMode.DARK
        else:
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
        self.show_main_layout()  # Cambiar a mostrar layout principal con sidebar
    
    def show_main_layout(self):
        """Muestra el layout principal con sidebar"""
        self.page.clean()
        
        # Determinar si mostrar etiquetas basado en el ancho
        # Si el ancho es menor a 150px, ocultar etiquetas
        show_labels = self.sidebar_width >= 150
        
        # Crear sidebar (colapsable y redimensionable)
        if not self.sidebar:
            self.sidebar = ft.NavigationRail(
                selected_index=self.current_page_index,
                label_type=ft.NavigationRailLabelType.ALL if show_labels else ft.NavigationRailLabelType.NONE,
                min_width=self.min_sidebar_width,
                min_extended_width=int(self.sidebar_width),
                extended=show_labels,  # Expandida solo si hay espacio para etiquetas
                destinations=[
                    ft.NavigationRailDestination(
                        icon=ft.Icons.DOWNLOAD,
                        selected_icon=ft.Icons.DOWNLOAD_OUTLINED,
                        label="Descargar",
                    ),
                    ft.NavigationRailDestination(
                        icon=ft.Icons.HISTORY,
                        selected_icon=ft.Icons.HISTORY_OUTLINED,
                        label="Historial",
                    ),
                ],
                on_change=self.on_sidebar_change,
            )
        else:
            # Actualizar índice seleccionado, ancho y visibilidad de etiquetas
            self.sidebar.selected_index = self.current_page_index
            self.sidebar.min_extended_width = int(self.sidebar_width)
            self.sidebar.extended = show_labels
            self.sidebar.label_type = ft.NavigationRailLabelType.ALL if show_labels else ft.NavigationRailLabelType.NONE
        
        # Botón para colapsar/expandir sidebar
        if not self.sidebar_toggle_btn:
            self.sidebar_toggle_btn = ft.IconButton(
                icon=ft.Icons.CHEVRON_LEFT if self.sidebar_visible else ft.Icons.CHEVRON_RIGHT,
                tooltip="Ocultar sidebar" if self.sidebar_visible else "Mostrar sidebar",
                on_click=self.toggle_sidebar,
            )
        else:
            # Actualizar icono y tooltip
            self.sidebar_toggle_btn.icon = ft.Icons.CHEVRON_LEFT if self.sidebar_visible else ft.Icons.CHEVRON_RIGHT
            self.sidebar_toggle_btn.tooltip = "Ocultar sidebar" if self.sidebar_visible else "Mostrar sidebar"
        
        # Obtener o crear página actual (reutilizar instancias)
        current_page = self.get_current_page()
        
        # Guardar referencia al wrapper para poder actualizarlo
        sidebar_wrapper_ref = {"container": None}
        
        # El botón toggle siempre debe estar visible, incluso cuando la sidebar está oculta
        # Contenedor de sidebar con ancho fijo
        sidebar_wrapper = ft.Container(
            content=ft.Column(
                [
                    self.sidebar_toggle_btn,  # Botón siempre visible
                    ft.Container(
                        content=self.sidebar,
                        visible=self.sidebar_visible,
                        expand=True,
                    ),
                ],
                spacing=0,
                tight=True,
                expand=True,
            ),
            width=self.sidebar_width if self.sidebar_visible else 50,  # Ancho mínimo para el botón cuando está oculta
            expand=False,  # No expandir, usar ancho fijo
        )
        sidebar_wrapper_ref["container"] = sidebar_wrapper
        
        # Control de redimensionamiento (splitter)
        def on_pan_start(e: ft.DragStartEvent):
            self.is_resizing = True
        
        def on_pan_update(e: ft.DragUpdateEvent):
            if self.is_resizing and self.sidebar_visible and sidebar_wrapper_ref["container"]:
                new_width = self.sidebar_width + e.delta_x
                # Limitar el ancho entre min y max
                new_width = max(self.min_sidebar_width, min(self.max_sidebar_width, new_width))
                if abs(new_width - self.sidebar_width) > 0.5:  # Solo actualizar si hay cambio significativo
                    self.sidebar_width = new_width
                    # Actualizar solo el ancho del contenedor sin recrear todo
                    sidebar_wrapper_ref["container"].width = self.sidebar_width
                    # Determinar si mostrar etiquetas basado en el nuevo ancho
                    show_labels = self.sidebar_width >= 150
                    # Actualizar ancho extendido y visibilidad de etiquetas del NavigationRail
                    if self.sidebar:
                        self.sidebar.min_extended_width = int(self.sidebar_width)
                        self.sidebar.extended = show_labels
                        self.sidebar.label_type = ft.NavigationRailLabelType.ALL if show_labels else ft.NavigationRailLabelType.NONE
                    # Guardar configuración del ancho
                    self.config_service.set_sidebar_width(int(self.sidebar_width))
                    # Actualizar solo la página, no recrear el layout
                    self.page.update()
        
        def on_pan_end(e: ft.DragEndEvent):
            self.is_resizing = False
        
        # Splitter (barra vertical arrastrable)
        splitter_container = ft.Container(
            width=6,
            bgcolor=ft.Colors.GREY_300,
            border=ft.border.only(
                right=ft.border.BorderSide(1, ft.Colors.GREY_400),
            ),
            expand=True,
        )
        
        splitter_handle = ft.GestureDetector(
            content=splitter_container,
            on_pan_start=on_pan_start,
            on_pan_update=on_pan_update,
            on_pan_end=on_pan_end,
        )
        
        # Divider condicional (splitter solo si sidebar está visible)
        divider = splitter_handle if self.sidebar_visible else ft.Container(width=0)
        
        # Contenedor del contenido principal (reutilizar si existe)
        if not self.content_container:
            self.content_container = ft.Container(
                content=current_page,
                expand=True,
            )
        else:
            # Solo actualizar el contenido si cambió la página
            self.content_container.content = current_page
        
        main_layout = ft.Row(
            [
                sidebar_wrapper,
                divider,
                self.content_container,
            ],
            expand=True,
            spacing=0,  # Sin espaciado entre elementos
        )
        
        # Solo agregar al page si no está ya agregado
        if len(self.page.controls) == 0:
            self.page.add(main_layout)
        else:
            # Si ya existe, actualizar solo el contenido
            self.page.controls[0] = main_layout
        
        self.page.update()
    
    def toggle_sidebar(self, e):
        """Alterna la visibilidad de la sidebar"""
        self.sidebar_visible = not self.sidebar_visible
        # Si se está mostrando, restaurar el ancho si era muy pequeño
        if self.sidebar_visible and self.sidebar_width < self.min_sidebar_width:
            self.sidebar_width = 200  # Ancho por defecto
        # Guardar configuración
        self.config_service.set_sidebar_visible(self.sidebar_visible)
        # Recargar layout para aplicar cambios
        self.show_main_layout()
    
    def get_current_page(self):
        """Obtiene la página actual según el índice (reutiliza instancias para mantener estado)"""
        if self.current_page_index == 0:
            # Página de descarga - reutilizar instancia si existe
            if not self.download_page_instance:
                self.download_page_instance = DownloadPage(
                    controller=self.download_controller,
                    page=self.page,
                    config_service=self.config_service
                )
            return self.download_page_instance.build()
        else:
            # Página de historial - reutilizar instancia si existe
            if not self.history_page_instance:
                self.history_page_instance = HistoryPage(
                    page=self.page,
                    database_service=self.database_service
                )
            return self.history_page_instance.build()
    
    def on_sidebar_change(self, e):
        """Callback cuando cambia la selección en la sidebar"""
        self.current_page_index = e.control.selected_index
        # Actualizar solo el contenido sin recrear todo el layout
        if self.content_container:
            current_page = self.get_current_page()
            self.content_container.content = current_page
            self.content_container.update()
        else:
            # Si no existe el contenedor, recargar todo
            self.show_main_layout()
    
    def navigate_to_page(self, index: int):
        """Navega a una página específica"""
        self.current_page_index = index
        if self.sidebar:
            self.sidebar.selected_index = index
        self.show_main_layout()
    
    def show_download(self):
        """Muestra la pantalla de descarga (método legacy, redirige a main_layout)"""
        self.navigate_to_page(0)
    
    def navigate_to(self, page_name: str):
        """Navega a una página específica (método legacy)"""
        if page_name == 'download':
            self.navigate_to_page(0)
        elif page_name == 'history':
            self.navigate_to_page(1)
        elif page_name == 'splash':
            self.show_splash()
    
    def run(self):
        """Ejecuta la aplicación"""
        # El error de flet-desktop es solo una advertencia, la app funciona sin él
        ft.app(target=self.main)

