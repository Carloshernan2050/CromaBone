"""Página de splash (inicio) en Flet"""
import os
import asyncio
from typing import Callable, Optional
import flet as ft


class SplashPage:
    """Página de inicio con logo (Single Responsibility)"""
    
    def __init__(self, on_complete: Optional[Callable] = None, page: Optional[ft.Page] = None):
        self.on_complete_callback = on_complete
        self.page = page
    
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
        """Construye la interfaz del splash"""
        logo_path = self._get_logo_path()
        
        # Contenedor principal centrado
        content = ft.Container(
            content=ft.Column(
                [
                    # Logo o texto
                    ft.Image(
                        src=logo_path if logo_path else None,
                        width=300,
                        height=300,
                        fit=ft.ImageFit.CONTAIN,
                    ) if logo_path else ft.Text(
                        "CromaBone",
                        size=48,
                        weight=ft.FontWeight.BOLD,
                    ),
                ],
                alignment=ft.MainAxisAlignment.CENTER,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=20,
            ),
            alignment=ft.alignment.center,
            expand=True,
        )
        
        # Programar transición después de 2 segundos usando Flet
        if self.page:
            self.page.run_task(self._schedule_transition)
        
        return content
    
    async def _schedule_transition(self):
        """Programa la transición después de 2 segundos"""
        await asyncio.sleep(2.0)
        if self.on_complete_callback:
            self.on_complete_callback()

