from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional
from models.download_type import DownloadType


@dataclass
class DownloadResult:
    success: bool
    message: str
    file_path: Optional[str] = None
    title: Optional[str] = None
    duration: Optional[int] = None
    file_size: Optional[int] = None


class IDownloadService(ABC):
    @abstractmethod
    async def download_media(
        self,
        url: str,
        download_type: DownloadType,
        format: Optional[str] = None
    ) -> DownloadResult:
        pass

