from typing import Callable, Optional
from models.download_model import DownloadModel, DownloadStatus
from models.download_type import DownloadType
from services.interfaces.i_download_service import IDownloadService
from utils.url_validator import UrlValidator


class DownloadController:
    def __init__(self, download_service: IDownloadService):
        self._download_service = download_service
        self._model = DownloadModel()
        self._on_model_changed: Optional[Callable[[DownloadModel], None]] = None
    
    @property
    def model(self) -> DownloadModel:
        return self._model
    
    def set_on_model_changed(self, callback: Callable[[DownloadModel], None]):
        """Establece el callback para cuando el modelo cambie"""
        self._on_model_changed = callback
    
    def update_url(self, url: str):
        """Actualiza la URL en el modelo"""
        self._model = self._model.copy_with(url=url)
        self._notify_listeners()
    
    def validate_url(self) -> bool:
        """Valida la URL"""
        error = UrlValidator.get_validation_error(self._model.url)
        if error:
            self._update_status(DownloadStatus.ERROR, error)
            return False
        return True
    
    async def download_audio(self, format: str = "mp3"):
        """Inicia la descarga de audio"""
        if not self.validate_url():
            return
        
        self._update_status(
            DownloadStatus.DOWNLOADING,
            f'Descargando audio en formato {format.upper()}...',
            download_type=DownloadType.AUDIO
        )
        
        await self._perform_download(DownloadType.AUDIO, format)
    
    async def download_video(self, format: str = "mp4"):
        """Inicia la descarga de video"""
        if not self.validate_url():
            return
        
        self._update_status(
            DownloadStatus.DOWNLOADING,
            f'Descargando video en formato {format.upper()}...',
            download_type=DownloadType.VIDEO
        )
        
        await self._perform_download(DownloadType.VIDEO, format)
    
    async def _perform_download(self, download_type: DownloadType, format: str = None):
        """Ejecuta la descarga"""
        try:
            result = await self._download_service.download_media(
                url=self._model.url,
                download_type=download_type,
                format=format
            )
            
            if result.success:
                self._update_status(
                    DownloadStatus.COMPLETED,
                    result.message,
                    file_path=result.file_path
                )
            else:
                self._update_status(
                    DownloadStatus.ERROR,
                    result.message
                )
        except Exception as e:
            self._update_status(
                DownloadStatus.ERROR,
                f'Error inesperado: {str(e)}'
            )
    
    def reset(self):
        """Resetea el modelo"""
        self._model = DownloadModel()
        self._notify_listeners()
    
    def _update_status(
        self,
        status: DownloadStatus,
        message: str,
        download_type: Optional[DownloadType] = None,
        file_path: Optional[str] = None,
        progress: Optional[float] = None
    ):
        """Actualiza el estado del modelo"""
        self._model = self._model.copy_with(
            status=status,
            message=message,
            download_type=download_type if download_type else self._model.download_type,
            file_path=file_path,
            progress=progress
        )
        self._notify_listeners()
    
    def _notify_listeners(self):
        """Notifica a los listeners del cambio"""
        if self._on_model_changed:
            self._on_model_changed(self._model)

