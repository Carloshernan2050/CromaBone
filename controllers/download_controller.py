from typing import Callable, Optional
from models.download_model import DownloadModel, DownloadStatus
from models.download_type import DownloadType
from services.interfaces.i_download_service import IDownloadService
from services.interfaces.i_database_service import IDatabaseService
from utils.url_validator import UrlValidator


class DownloadController:
    def __init__(
        self, 
        download_service: IDownloadService,
        database_service: Optional[IDatabaseService] = None
    ):
        self._download_service = download_service
        self._database_service = database_service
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
                
                # Guardar en historial si tenemos database_service
                if self._database_service:
                    await self._save_to_history(
                        url=self._model.url,
                        title=result.title,
                        download_type=download_type,
                        format=format or ('mp3' if download_type == DownloadType.AUDIO else 'mp4'),
                        file_path=result.file_path,
                        file_size=result.file_size,
                        duration=result.duration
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
    
    async def _save_to_history(
        self,
        url: str,
        title: Optional[str],
        download_type: DownloadType,
        format: str,
        file_path: Optional[str],
        file_size: Optional[int],
        duration: Optional[int]
    ):
        """Guarda la descarga en el historial"""
        if not self._database_service:
            return
        
        try:
            # Conectar si no está conectado
            if not await self._database_service.is_connected():
                await self._database_service.connect()
            
            # Insertar en download_history
            query = """
                INSERT INTO download_history 
                (url, title, download_type, format, file_path, file_size, duration)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """
            params = (
                url,
                title or "Sin título",
                download_type.value,
                format,
                file_path or "",
                file_size or 0,
                duration or 0
            )
            
            await self._database_service.execute_update(query, params)
        except Exception as e:
            # No fallar la descarga si falla el guardado del historial
            print(f"Error guardando en historial: {e}")
    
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

