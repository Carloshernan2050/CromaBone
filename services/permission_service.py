import platform
from services.interfaces.i_permission_service import IPermissionService


class PermissionService(IPermissionService):
    async def request_storage_permission(self) -> bool:
        """Solicita permisos de almacenamiento"""
        try:
            if platform.system() == 'Android':
                from android.permissions import request_permissions, Permission
                request_permissions([Permission.WRITE_EXTERNAL_STORAGE])
                return True
            return True  # En desktop no se requieren permisos
        except Exception:
            return True
    
    async def has_storage_permission(self) -> bool:
        """Verifica si tiene permisos de almacenamiento"""
        try:
            if platform.system() == 'Android':
                from android.permissions import check_permission, Permission
                return check_permission(Permission.WRITE_EXTERNAL_STORAGE)
            return True  # En desktop siempre tiene permisos
        except Exception:
            return True

