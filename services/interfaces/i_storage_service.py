from abc import ABC, abstractmethod
from typing import Optional


class IStorageService(ABC):
    @abstractmethod
    async def get_download_directory(self) -> Optional[str]:
        pass
    
    @abstractmethod
    async def is_directory_accessible(self, path: str) -> bool:
        pass

