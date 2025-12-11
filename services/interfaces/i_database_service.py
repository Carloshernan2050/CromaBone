from abc import ABC, abstractmethod
from typing import Optional, List, Dict, Any


class IDatabaseService(ABC):
    """Interfaz para el servicio de base de datos (DIP - Dependency Inversion Principle)"""
    
    @abstractmethod
    async def connect(self) -> bool:
        """Establece conexión con la base de datos"""
        pass
    
    @abstractmethod
    async def disconnect(self) -> None:
        """Cierra la conexión con la base de datos"""
        pass
    
    @abstractmethod
    async def is_connected(self) -> bool:
        """Verifica si hay una conexión activa"""
        pass
    
    @abstractmethod
    async def execute_query(self, query: str, params: Optional[tuple] = None) -> Optional[List[Dict[str, Any]]]:
        """Ejecuta una consulta SELECT y retorna los resultados"""
        pass
    
    @abstractmethod
    async def execute_update(self, query: str, params: Optional[tuple] = None) -> int:
        """Ejecuta una consulta INSERT/UPDATE/DELETE y retorna el número de filas afectadas"""
        pass
    
    @abstractmethod
    async def execute_transaction(self, queries: List[tuple]) -> bool:
        """Ejecuta múltiples consultas en una transacción"""
        pass

