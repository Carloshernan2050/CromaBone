import asyncio
from kivymd.app import MDApp
from views.download_view import DownloadView
from controllers.download_controller import DownloadController
from services.download_service import DownloadService
from services.permission_service import PermissionService
from services.storage_service import StorageService


class CromaBoneApp(MDApp):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Inyección de dependencias (DIP)
        self.permission_service = PermissionService()
        self.storage_service = StorageService()
        self.download_service = DownloadService(
            permission_service=self.permission_service,
            storage_service=self.storage_service
        )
        self.download_controller = DownloadController(
            download_service=self.download_service
        )
    
    def build(self):
        self.theme_cls.theme_style = "Light"
        self.theme_cls.primary_palette = "Purple"
        
        # Crear y retornar la vista principal
        return DownloadView(controller=self.download_controller)


def main():
    app = CromaBoneApp()
    app.run()


if __name__ == '__main__':
    main()

