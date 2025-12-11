from views.flet_app import CromaBoneApp
from controllers.download_controller import DownloadController
from services.download_service import DownloadService
from services.permission_service import PermissionService
from services.storage_service import StorageService
from services.database_service import DatabaseService
from utils.constants import AppConstants
import asyncio


async def initialize_database():
    """Inicializa y verifica la conexión a la base de datos"""
    database_service = DatabaseService(
        host=AppConstants.DB_HOST,
        port=AppConstants.DB_PORT,
        user=AppConstants.DB_USER,
        password=AppConstants.DB_PASSWORD,
        database=AppConstants.DB_NAME
    )
    
    # Crear base de datos si no existe (se hace automáticamente en connect())
    connected = await database_service.connect()
    if connected:
        print(f"[OK] Conexion exitosa a MySQL - Base de datos: {AppConstants.DB_NAME}")
        # Verificar y crear tablas si no existen
        await create_tables_if_not_exist(database_service)
        await database_service.disconnect()
        return database_service
    else:
        print(f"[ERROR] Error conectando a MySQL - Base de datos: {AppConstants.DB_NAME}")
        return None


async def create_tables_if_not_exist(database_service: DatabaseService):
    """Crea las tablas si no existen"""
    try:
        # Tabla para almacenar información de descargas
        create_downloads_table = """
        CREATE TABLE IF NOT EXISTS downloads (
            id INT AUTO_INCREMENT PRIMARY KEY,
            url VARCHAR(500) NOT NULL,
            download_type ENUM('audio', 'video') NOT NULL,
            format VARCHAR(10) NOT NULL,
            file_path VARCHAR(500),
            file_name VARCHAR(255),
            file_size BIGINT,
            status ENUM('pending', 'downloading', 'completed', 'error') DEFAULT 'pending',
            error_message TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            completed_at TIMESTAMP NULL,
            INDEX idx_url (url(255)),
            INDEX idx_status (status),
            INDEX idx_created_at (created_at)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
        """
        
        # Tabla para almacenar historial de descargas
        create_history_table = """
        CREATE TABLE IF NOT EXISTS download_history (
            id INT AUTO_INCREMENT PRIMARY KEY,
            download_id INT,
            url VARCHAR(500) NOT NULL,
            title VARCHAR(255),
            download_type ENUM('audio', 'video') NOT NULL,
            format VARCHAR(10) NOT NULL,
            file_path VARCHAR(500),
            file_size BIGINT,
            duration INT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (download_id) REFERENCES downloads(id) ON DELETE SET NULL,
            INDEX idx_url (url(255)),
            INDEX idx_created_at (created_at)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
        """
        
        await database_service.execute_update(create_downloads_table)
        await database_service.execute_update(create_history_table)
    except Exception as e:
        print(f"Advertencia: Error creando tablas: {e}")


def main():
    try:
        # Inyección de dependencias (DIP) - Principio de Inversión de Dependencias
        permission_service = PermissionService()
        storage_service = StorageService()
        
        # Inicializar base de datos
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        database_service = loop.run_until_complete(initialize_database())
        
        download_service = DownloadService(
            permission_service=permission_service,
            storage_service=storage_service
        )
        download_controller = DownloadController(
            download_service=download_service,
            database_service=database_service
        )
        
        # Crear y ejecutar la aplicación de Flet
        # La app mostrará primero el splash y luego la interfaz automáticamente
        app = CromaBoneApp(
            download_controller=download_controller,
            database_service=database_service  # Pasar database_service para historial
        )
        app.run()
    except Exception as e:
        print(f"Error fatal en la aplicación: {e}")
        import traceback
        traceback.print_exc()
        input("Presiona Enter para salir...")


if __name__ == '__main__':
    main()

