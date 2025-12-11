"""
Script para inicializar la base de datos MySQL
Ejecuta este script una vez para crear las tablas necesarias
"""
import asyncio
import sys
import os

# Agregar el directorio raíz al path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from services.database_service import DatabaseService
from utils.constants import AppConstants


async def create_tables(database_service: DatabaseService):
    """Crea las tablas necesarias en la base de datos"""
    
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
    
    try:
        # Crear tablas
        print("Creando tabla 'downloads'...")
        rows_affected = await database_service.execute_update(create_downloads_table)
        print(f"✓ Tabla 'downloads' creada/verificada")
        
        print("Creando tabla 'download_history'...")
        rows_affected = await database_service.execute_update(create_history_table)
        print(f"✓ Tabla 'download_history' creada/verificada")
        
        print("\n✓ Base de datos inicializada correctamente")
        return True
    except Exception as e:
        print(f"✗ Error creando tablas: {e}")
        return False


async def main():
    """Función principal"""
    print("=== Inicialización de Base de Datos MySQL ===\n")
    print(f"Host: {AppConstants.DB_HOST}")
    print(f"Puerto: {AppConstants.DB_PORT}")
    print(f"Usuario: {AppConstants.DB_USER}")
    print(f"Base de datos: {AppConstants.DB_NAME}\n")
    
    # Crear servicio de base de datos
    database_service = DatabaseService(
        host=AppConstants.DB_HOST,
        port=AppConstants.DB_PORT,
        user=AppConstants.DB_USER,
        password=AppConstants.DB_PASSWORD,
        database=AppConstants.DB_NAME
    )
    
    # Crear base de datos si no existe
    print("Verificando/Creando base de datos...")
    db_created = await database_service.create_database_if_not_exists()
    if db_created:
        print(f"✓ Base de datos '{AppConstants.DB_NAME}' verificada/creada")
    else:
        print(f"✗ Error creando base de datos '{AppConstants.DB_NAME}'")
        return
    
    # Conectar
    print("\nConectando a MySQL...")
    connected = await database_service.connect()
    
    if not connected:
        print("✗ No se pudo conectar a MySQL. Verifica la configuración.")
        return
    
    print("✓ Conexión exitosa\n")
    
    # Crear tablas
    success = await create_tables(database_service)
    
    # Desconectar
    await database_service.disconnect()
    
    if success:
        print("\n✓ Proceso completado exitosamente")
    else:
        print("\n✗ Hubo errores durante la inicialización")
        sys.exit(1)


if __name__ == '__main__':
    asyncio.run(main())

