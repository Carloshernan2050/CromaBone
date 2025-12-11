"""Interfaz para vistas (SOLID - Dependency Inversion)"""
from abc import ABC, abstractmethod
from typing import Optional
from kivy.uix.screen import Screen


class IView(ABC):
    """Interfaz que deben implementar todas las vistas (SOLID - Interface Segregation)"""
    
    @abstractmethod
    def get_screen(self) -> Screen:
        """Retorna la Screen de Kivy asociada a esta vista"""
        pass
    
    @abstractmethod
    def on_enter(self):
        """Se llama cuando la vista entra en pantalla"""
        pass
    
    @abstractmethod
    def on_leave(self):
        """Se llama cuando la vista sale de pantalla"""
        pass

