from views.download_view import DownloadView
from controllers.download_controller import DownloadController
from services.download_service import DownloadService
from services.permission_service import PermissionService
from services.storage_service import StorageService


def main():
    # Inyección de dependencias (DIP) - Principio de Inversión de Dependencias
    permission_service = PermissionService()
    storage_service = StorageService()
    download_service = DownloadService(
        permission_service=permission_service,
        storage_service=storage_service
    )
    download_controller = DownloadController(
        download_service=download_service
    )
    
    # Crear y ejecutar la vista principal
    # La vista mostrará primero el splash y luego la interfaz automáticamente
    app = DownloadView(controller=download_controller)
    app.run()


if __name__ == '__main__':
    main()

