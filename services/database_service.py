try:
    import mysql.connector  # type: ignore[reportMissingImports]
    from mysql.connector import Error, pooling  # type: ignore[reportMissingImports]
except ImportError:
    raise ImportError(
        "mysql-connector-python no está instalado. "
        "Instálalo con: pip install mysql-connector-python"
    )

from typing import Optional, List, Dict, Any
from services.interfaces.i_database_service import IDatabaseService
import os


class DatabaseService(IDatabaseService):
    """Servicio para manejar conexiones y operaciones con MySQL (Single Responsibility)"""
    
    def __init__(
        self,
        host: Optional[str] = None,
        port: Optional[int] = None,
        user: Optional[str] = None,
        password: Optional[str] = None,
        database: Optional[str] = None
    ):
        """
        Inicializa el servicio de base de datos
        
        Args:
            host: Host de MySQL (por defecto desde variable de entorno o 'localhost')
            port: Puerto de MySQL (por defecto desde variable de entorno o 3306)
            user: Usuario de MySQL (por defecto desde variable de entorno o 'root')
            password: Contraseña de MySQL (por defecto desde variable de entorno o '')
            database: Nombre de la base de datos (por defecto 'CromaBone')
        """
        self._host = host or os.getenv('MYSQL_HOST', 'localhost')
        self._port = port or int(os.getenv('MYSQL_PORT', '3306'))
        self._user = user or os.getenv('MYSQL_USER', 'root')
        self._password = password or os.getenv('MYSQL_PASSWORD', '')
        self._database = database or os.getenv('MYSQL_DATABASE', 'CromaBone')
        
        self._connection_pool: Optional[pooling.MySQLConnectionPool] = None
        self._connection: Optional[mysql.connector.MySQLConnection] = None
    
    def create_database_if_not_exists(self) -> bool:
        """Crea la base de datos si no existe"""
        try:
            # Conectar sin especificar base de datos
            temp_connection = mysql.connector.connect(
                host=self._host,
                port=self._port,
                user=self._user,
                password=self._password
            )
            
            cursor = temp_connection.cursor()
            # Crear base de datos si no existe
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{self._database}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
            cursor.close()
            temp_connection.close()
            return True
        except Error as e:
            print(f"Error creando base de datos: {e}")
            return False
    
    async def connect(self) -> bool:
        """Establece conexión con la base de datos"""
        try:
            # Primero, asegurarse de que la base de datos existe
            self.create_database_if_not_exists()
            
            # Crear pool de conexiones para mejor rendimiento
            if self._connection_pool is None:
                self._connection_pool = pooling.MySQLConnectionPool(
                    pool_name="cromabone_pool",
                    pool_size=5,
                    pool_reset_session=True,
                    host=self._host,
                    port=self._port,
                    user=self._user,
                    password=self._password,
                    database=self._database,
                    autocommit=False
                )
            
            # Obtener conexión del pool
            if self._connection_pool is None:
                return False
            self._connection = self._connection_pool.get_connection()
            
            # Verificar conexión
            if self._connection and self._connection.is_connected():
                return True
            return False
        except Error as e:
            print(f"Error conectando a MySQL: {e}")
            return False
    
    async def disconnect(self) -> None:
        """Cierra la conexión con la base de datos"""
        try:
            if self._connection and self._connection.is_connected():
                self._connection.close()
            self._connection = None
        except Error as e:
            print(f"Error cerrando conexión: {e}")
    
    async def is_connected(self) -> bool:
        """Verifica si hay una conexión activa"""
        try:
            if self._connection is None:
                return False
            return self._connection.is_connected()
        except Exception:
            return False
    
    async def execute_query(self, query: str, params: Optional[tuple] = None) -> Optional[List[Dict[str, Any]]]:
        """Ejecuta una consulta SELECT y retorna los resultados"""
        if (not await self.is_connected() and not await self.connect()) or self._connection is None:
            return None
        
        cursor = None
        try:
            cursor = self._connection.cursor(dictionary=True)
            cursor.execute(query, params or ())
            results = cursor.fetchall()
            return results
        except Error as e:
            print(f"Error ejecutando query: {e}")
            return None
        finally:
            if cursor:
                cursor.close()
    
    async def execute_update(self, query: str, params: Optional[tuple] = None) -> int:
        """Ejecuta una consulta INSERT/UPDATE/DELETE y retorna el número de filas afectadas"""
        if (not await self.is_connected() and not await self.connect()) or self._connection is None:
            return 0
        
        cursor = None
        try:
            cursor = self._connection.cursor()
            cursor.execute(query, params or ())
            self._connection.commit()
            return cursor.rowcount
        except Error as e:
            if self._connection:
                self._connection.rollback()
            print(f"Error ejecutando update: {e}")
            return 0
        finally:
            if cursor:
                cursor.close()
    
    async def execute_transaction(self, queries: List[tuple]) -> bool:
        """
        Ejecuta múltiples consultas en una transacción
        
        Args:
            queries: Lista de tuplas (query, params) a ejecutar
        
        Returns:
            True si todas las consultas se ejecutaron correctamente, False en caso contrario
        """
        if (not await self.is_connected() and not await self.connect()) or self._connection is None:
            return False
        
        cursor = None
        try:
            cursor = self._connection.cursor()
            for query, params in queries:
                cursor.execute(query, params or ())
            self._connection.commit()
            return True
        except Error as e:
            if self._connection:
                self._connection.rollback()
            print(f"Error en transacción: {e}")
            return False
        finally:
            if cursor:
                cursor.close()

