"""Página de historial de descargas en Flet"""
import asyncio
from typing import Optional, List
import flet as ft
from services.database_service import DatabaseService


class HistoryPage:
    """Página de historial de descargas (Single Responsibility)"""
    
    def __init__(self, page: Optional[ft.Page] = None, database_service: Optional[DatabaseService] = None):
        self.page = page
        self.database_service = database_service
        self.history_list: Optional[ft.ListView] = None
        # Contenedor construido (para reutilización)
        self._built_container: Optional[ft.Container] = None
    
    async def load_history(self):
        """Carga el historial desde la base de datos"""
        if not self.database_service or not self.page:
            return
        
        try:
            # Conectar a la base de datos
            await self.database_service.connect()
            
            # Consultar historial
            query = """
                SELECT url, title, download_type, format, file_path, file_size, 
                       created_at, duration
                FROM download_history
                ORDER BY created_at DESC
                LIMIT 100
            """
            results = await self.database_service.execute_query(query)
            
            # Actualizar la lista
            if self.history_list:
                self.history_list.controls.clear()
                
                if results:
                    for row in results:
                        # Los resultados vienen como diccionarios (dictionary=True)
                        url = row.get('url') or "N/A"
                        title = row.get('title') or "Sin título"
                        download_type = row.get('download_type') or "unknown"
                        format = row.get('format') or "N/A"
                        file_path = row.get('file_path') or "N/A"
                        file_size = row.get('file_size') or 0
                        created_at = row.get('created_at') or ""
                        duration = row.get('duration') or 0
                        
                        # Crear tarjeta de historial
                        history_card = self._create_history_card(
                            url, title, download_type, format, 
                            file_path, file_size, created_at, duration
                        )
                        self.history_list.controls.append(history_card)
                else:
                    # Mensaje cuando no hay historial
                    empty_msg = ft.Container(
                        content=ft.Column(
                            [
                                ft.Icon(ft.Icons.HISTORY, size=64, color=ft.Colors.GREY_400),
                                ft.Text(
                                    "No hay historial de descargas",
                                    size=16,
                                    color=ft.Colors.GREY,
                                ),
                                ft.Text(
                                    "Las descargas completadas aparecerán aquí",
                                    size=12,
                                    color=ft.Colors.GREY_600,
                                ),
                            ],
                            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                            spacing=10,
                        ),
                        alignment=ft.alignment.center,
                        padding=40,
                    )
                    self.history_list.controls.append(empty_msg)
                
                self.history_list.update()
            
            await self.database_service.disconnect()
        except Exception as e:
            if self.page:
                # Mostrar error
                def close_dialog(event):
                    self.page.dialog.open = False
                    self.page.update()
                
                error_dialog = ft.AlertDialog(
                    title=ft.Text("Error"),
                    content=ft.Text(f"Error cargando historial: {str(e)}"),
                    actions=[ft.TextButton("OK", on_click=close_dialog)],
                )
                self.page.dialog = error_dialog
                error_dialog.open = True
                self.page.update()
    
    def _create_history_card(self, url, title, download_type, format, file_path, file_size, created_at, duration):
        """Crea una tarjeta para un elemento del historial"""
        # Icono según tipo
        type_icon = ft.Icons.AUDIOTRACK if download_type == "audio" else ft.Icons.VIDEO_LIBRARY
        type_color = ft.Colors.PURPLE_400 if download_type == "audio" else ft.Colors.BLUE_400
        
        # Formatear tamaño de archivo
        size_str = self._format_file_size(file_size)
        
        # Formatear fecha
        date_str = str(created_at)[:19] if created_at else "N/A"
        
        return ft.Card(
            content=ft.Container(
                content=ft.Column(
                    [
                        ft.Row(
                            [
                                ft.Icon(type_icon, color=type_color, size=24),
                                ft.Text(
                                    title,
                                    size=16,
                                    weight=ft.FontWeight.BOLD,
                                    expand=True,
                                ),
                            ],
                            spacing=10,
                        ),
                        ft.Text(f"Tipo: {download_type.upper()} | Formato: {format.upper()}", size=12),
                        ft.Text(f"Tamaño: {size_str}", size=12),
                        ft.Text(f"Fecha: {date_str}", size=12, color=ft.Colors.GREY),
                        ft.Text(f"URL: {url[:80]}..." if len(url) > 80 else f"URL: {url}", size=11, color=ft.Colors.GREY),
                    ],
                    spacing=5,
                    tight=True,
                ),
                padding=15,
            ),
        )
    
    def _format_file_size(self, size_bytes: int) -> str:
        """Formatea el tamaño del archivo"""
        if not size_bytes:
            return "N/A"
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.1f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.1f} TB"
    
    def build(self) -> ft.Container:
        """Construye la interfaz de usuario (reutiliza si ya fue construida)"""
        # Si ya fue construida, reutilizar el contenedor
        if self._built_container is not None:
            return self._built_container
        
        # Título
        title = ft.Text(
            "Historial de Descargas",
            size=32,
            weight=ft.FontWeight.BOLD,
        )
        
        # Botón refrescar
        def refresh_click(e):
            if self.page:
                self.page.run_task(self.load_history)
        
        refresh_btn = ft.IconButton(
            icon=ft.Icons.REFRESH,
            tooltip="Actualizar historial",
            on_click=refresh_click,
        )
        
        title_row = ft.Row(
            [title, refresh_btn],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
        )
        
        # Lista de historial
        self.history_list = ft.ListView(
            expand=True,
            spacing=10,
            padding=10,
        )
        
        # Cargar historial al construir
        if self.page:
            self.page.run_task(self.load_history)
        
        # Layout principal
        main_column = ft.Column(
            [
                title_row,
                ft.Divider(),
                self.history_list,
            ],
            spacing=15,
            expand=True,
        )
        
        container = ft.Container(
            content=main_column,
            padding=20,
            expand=True,
        )
        # Guardar referencia para reutilización
        self._built_container = container
        return container

