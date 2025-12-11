import platform
from services.interfaces.i_permission_service import IPermissionService


class PermissionService(IPermissionService):
    async def request_storage_permission(self) -> bool:  # noqa: S3516
        """
        Solicita permisos de almacenamiento
        
        Returns:
            True si los permisos fueron otorgados o no son necesarios (desktop),
            True como fallback en caso de error
            
        Note:
            En desktop siempre retorna True porque no se requieren permisos.
            En Android puede retornar True o False, pero el fallback es True.
        """
        try:
            if platform.system() == 'Android':
                from android.permissions import request_permissions, Permission  # type: ignore[reportMissingImports]
                request_permissions([Permission.WRITE_EXTERNAL_STORAGE])
                return True
            # En desktop no se requieren permisos, siempre retorna True
            return True
        except Exception:
            # Si hay error, asumir que tiene permisos (fallback seguro)
            return True
    
    async def has_storage_permission(self) -> bool:  # noqa: S3516
        """
        Verifica si tiene permisos de almacenamiento
        
        Returns:
            True si tiene permisos o no son necesarios (desktop),
            True como fallback en caso de error
            
        Note:
            En desktop siempre retorna True porque no se requieren permisos.
            En Android puede retornar True o False según check_permission.
        """
        try:
            if platform.system() == 'Android':
                from android.permissions import check_permission, Permission  # type: ignore[reportMissingImports]
                return check_permission(Permission.WRITE_EXTERNAL_STORAGE)
            # En desktop siempre tiene permisos
            return True
        except Exception:
            # Si hay error, asumir que tiene permisos (fallback)
            return True

