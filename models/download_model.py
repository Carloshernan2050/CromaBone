from enum import Enum
from typing import Optional
from .download_type import DownloadType


class DownloadStatus(Enum):
    IDLE = "idle"
    DOWNLOADING = "downloading"
    COMPLETED = "completed"
    ERROR = "error"


class DownloadModel:
    def __init__(
        self,
        url: Optional[str] = None,
        download_type: Optional[DownloadType] = None,
        status: DownloadStatus = DownloadStatus.IDLE,
        message: Optional[str] = None,
        file_path: Optional[str] = None,
        progress: Optional[float] = None
    ):
        self.url = url
        self.download_type = download_type
        self.status = status
        self.message = message
        self.file_path = file_path
        self.progress = progress
    
    def copy_with(
        self,
        url: Optional[str] = None,
        download_type: Optional[DownloadType] = None,
        status: Optional[DownloadStatus] = None,
        message: Optional[str] = None,
        file_path: Optional[str] = None,
        progress: Optional[float] = None
    ) -> 'DownloadModel':
        return DownloadModel(
            url=url if url is not None else self.url,
            download_type=download_type if download_type is not None else self.download_type,
            status=status if status is not None else self.status,
            message=message if message is not None else self.message,
            file_path=file_path if file_path is not None else self.file_path,
            progress=progress if progress is not None else self.progress
        )
    
    @property
    def is_downloading(self) -> bool:
        return self.status == DownloadStatus.DOWNLOADING
    
    @property
    def is_completed(self) -> bool:
        return self.status == DownloadStatus.COMPLETED
    
    @property
    def has_error(self) -> bool:
        return self.status == DownloadStatus.ERROR

