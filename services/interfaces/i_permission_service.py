from abc import ABC, abstractmethod


class IPermissionService(ABC):
    @abstractmethod
    async def request_storage_permission(self) -> bool:
        pass
    
    @abstractmethod
    async def has_storage_permission(self) -> bool:
        pass

