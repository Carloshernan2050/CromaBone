import subprocess
import asyncio
from typing import List
from services.interfaces.i_download_service import IDownloadService, DownloadResult
from services.interfaces.i_permission_service import IPermissionService
from services.interfaces.i_storage_service import IStorageService
from models.download_type import DownloadType
from utils.constants import AppConstants


class DownloadService(IDownloadService):
    def __init__(
        self,
        permission_service: IPermissionService,
        storage_service: IStorageService
    ):
        self._permission_service = permission_service
        self._storage_service = storage_service
    
    async def download_media(
        self,
        url: str,
        download_type: DownloadType
    ) -> DownloadResult:
        """Descarga el media desde la URL"""
        try:
            # Verificar permisos
            has_permission = await self._permission_service.has_storage_permission()
            if not has_permission:
                granted = await self._permission_service.request_storage_permission()
                if not granted:
                    return DownloadResult(
                        success=False,
                        message='Permisos de almacenamiento denegados'
                    )
            
            # Obtener directorio de descargas
            directory = await self._storage_service.get_download_directory()
            if not directory:
                return DownloadResult(
                    success=False,
                    message='No se pudo acceder al directorio de descargas'
                )
            
            # Ejecutar descarga
            result = await self._execute_download(
                url=url,
                download_type=download_type,
                output_path=directory
            )
            
            return result
        except Exception as e:
            return DownloadResult(
                success=False,
                message=f'Error: {str(e)}'
            )
    
    async def _execute_download(
        self,
        url: str,
        download_type: DownloadType,
        output_path: str
    ) -> DownloadResult:
        """Ejecuta yt-dlp para descargar el media"""
        try:
            is_audio = download_type == DownloadType.AUDIO
            format_option = AppConstants.AUDIO_FORMAT_OPTION if is_audio \
                else AppConstants.VIDEO_FORMAT_OPTION
            
            arguments = self._build_yt_dlp_arguments(
                url=url,
                format_option=format_option,
                output_path=output_path,
                is_audio=is_audio
            )
            
            # Ejecutar yt-dlp en un proceso asíncrono
            process = await asyncio.create_subprocess_exec(
                'yt-dlp',
                *arguments,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            stdout, stderr = await process.communicate()
            
            if process.returncode != 0:
                error_message = stderr.decode() if stderr else \
                    f'Código de salida: {process.returncode}'
                return DownloadResult(
                    success=False,
                    message=f'Error al descargar: {error_message}'
                )
            
            return DownloadResult(
                success=True,
                message='Descarga completada exitosamente',
                file_path=output_path
            )
        except FileNotFoundError:
            return DownloadResult(
                success=False,
                message='yt-dlp no está instalado. Por favor, instálalo primero.'
            )
        except Exception as e:
            return DownloadResult(
                success=False,
                message=f'Error ejecutando yt-dlp: {str(e)}'
            )
    
    def _build_yt_dlp_arguments(
        self,
        url: str,
        format_option: str,
        output_path: str,
        is_audio: bool
    ) -> List[str]:
        """Construye los argumentos para yt-dlp"""
        arguments = [
            url,
            '-f',
            format_option,
            '-o',
            f'{output_path}/%(title)s.%(ext)s'
        ]
        
        if is_audio:
            arguments.extend([
                '--extract-audio',
                '--audio-format',
                AppConstants.AUDIO_FORMAT
            ])
        
        return arguments

