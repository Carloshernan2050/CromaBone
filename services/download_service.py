import subprocess
import asyncio
from typing import List, Optional
from services.interfaces.i_download_service import IDownloadService, DownloadResult
from services.interfaces.i_permission_service import IPermissionService
from services.interfaces.i_storage_service import IStorageService
from models.download_type import DownloadType
from utils.constants import AppConstants


class DownloadService(IDownloadService):
    # Constante para el patrón de extensión de archivo
    EXT_PATTERN = '.%(ext)s'
    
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
        download_type: DownloadType,
        format: Optional[str] = None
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
                output_path=directory,
                format=format
            )
            
            return result
        except Exception as e:
            return DownloadResult(
                success=False,
                message=f'Error: {str(e)}'
            )
    
    def _check_ffmpeg_error(self, error_output: str) -> Optional[DownloadResult]:
        """Verifica si el error es por falta de ffmpeg"""
        if 'ffmpeg' in error_output.lower() or 'ffprobe' in error_output.lower():
            import shutil
            if shutil.which('ffmpeg') is None:
                return DownloadResult(
                    success=False,
                    message='ffmpeg no está instalado. Para convertir a MP3, instala ffmpeg:\n\n'
                           'Opción 1 (recomendada): Usa winget:\n'
                           '  winget install ffmpeg\n\n'
                           'Opción 2: Descarga desde https://ffmpeg.org/download.html\n\n'
                           'O descarga el audio en formato M4A (no requiere ffmpeg)'
                )
        return None
    
    def _extract_error_message(self, error_output: str, returncode: int) -> str:
        """Extrae el mensaje de error más relevante"""
        if error_output:
            error_lines = error_output.split('\n')
            error_message = next(
                (line for line in error_lines if 'ERROR' in line or 'error' in line.lower()),
                error_output[:200]
            )
        else:
            error_message = f'Código de salida: {returncode}'
        return error_message
    
    def _handle_download_error(
        self,
        stderr: Optional[bytes],
        returncode: int
    ) -> DownloadResult:
        """Maneja errores durante la descarga"""
        error_output = stderr.decode('utf-8', errors='ignore') if stderr else ''
        
        # Verificar si el error es por falta de ffmpeg
        ffmpeg_error = self._check_ffmpeg_error(error_output)
        if ffmpeg_error:
            return ffmpeg_error
        
        # Extraer mensaje de error
        error_message = self._extract_error_message(error_output, returncode)
        return DownloadResult(
            success=False,
            message=f'Error al descargar: {error_message}'
        )
    
    def _process_successful_download(
        self,
        stdout: Optional[bytes],
        output_path: str,
        title: Optional[str] = None,
        duration: Optional[int] = None
    ) -> DownloadResult:
        """Procesa una descarga exitosa"""
        import os
        
        stdout_output = stdout.decode('utf-8', errors='ignore') if stdout else ''
        downloaded_file = self._extract_downloaded_filename(stdout_output, output_path)
        
        # Obtener tamaño del archivo si existe
        file_size = None
        if downloaded_file and os.path.exists(downloaded_file):
            try:
                file_size = os.path.getsize(downloaded_file)
            except Exception:
                pass
        
        success_message = 'Descarga completada exitosamente'
        if downloaded_file:
            success_message = f'Descarga completada: {os.path.basename(downloaded_file)}'
        
        return DownloadResult(
            success=True,
            message=success_message,
            file_path=downloaded_file if downloaded_file else output_path,
            title=title,
            duration=duration,
            file_size=file_size
        )
    
    async def _execute_download(
        self,
        url: str,
        download_type: DownloadType,
        output_path: str,
        format: Optional[str] = None
    ) -> DownloadResult:
        """Ejecuta yt-dlp para descargar el media"""
        try:
            is_audio = download_type == DownloadType.AUDIO
            format_option = AppConstants.AUDIO_FORMAT_OPTION if is_audio \
                else AppConstants.VIDEO_FORMAT_OPTION
            
            # Primero obtener información del video (title, duration)
            video_info = await self._get_video_info(url)
            
            arguments = self._build_yt_dlp_arguments(
                url=url,
                format_option=format_option,
                output_path=output_path,
                is_audio=is_audio,
                format=format
            )
            
            # Ejecutar yt-dlp como módulo de Python (más confiable en Windows)
            import sys
            process = await asyncio.create_subprocess_exec(
                sys.executable, '-m', 'yt_dlp',
                *arguments,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            stdout, stderr = await process.communicate()
            
            if process.returncode and process.returncode != 0:
                return self._handle_download_error(stderr, process.returncode)
            
            return self._process_successful_download(
                stdout, 
                output_path,
                title=video_info.get('title') if video_info else None,
                duration=video_info.get('duration') if video_info else None
            )
        except FileNotFoundError as e:
            return DownloadResult(
                success=False,
                message=f'yt-dlp no se encontró. Error: {str(e)}. Asegúrate de que esté instalado con: pip install yt-dlp'
            )
        except Exception as e:
            return DownloadResult(
                success=False,
                message=f'Error ejecutando yt-dlp: {str(e)}'
            )
    
    async def _get_video_info(self, url: str) -> Optional[dict]:
        """Obtiene información del video sin descargarlo"""
        try:
            import sys
            import json
            
            # Ejecutar yt-dlp con --dump-json para obtener información
            process = await asyncio.create_subprocess_exec(
                sys.executable, '-m', 'yt_dlp',
                '--dump-json',
                '--no-warnings',
                url,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            stdout, stderr = await process.communicate()
            
            if process.returncode == 0 and stdout:
                info = json.loads(stdout.decode('utf-8', errors='ignore'))
                return {
                    'title': info.get('title'),
                    'duration': info.get('duration')
                }
        except Exception:
            # Si falla, continuar sin la información
            pass
        return None
    
    def _build_yt_dlp_arguments(
        self,
        url: str,
        format_option: str,
        output_path: str,
        is_audio: bool,
        format: Optional[str] = None
    ) -> List[str]:
        """Construye los argumentos para yt-dlp"""
        import os
        import shutil
        
        # Verificar si ffmpeg está disponible
        ffmpeg_available = shutil.which('ffmpeg') is not None
        
        # Asegurar que el path use el separador correcto para Windows
        output_template = os.path.join(output_path, '%(title)s.%(ext)s')
        # Reemplazar backslashes con forward slashes para yt-dlp
        output_template = output_template.replace('\\', '/')
        
        arguments = [
            url,
            '-f',
            format_option,
            '-o',
            output_template,
            '--no-warnings',  # Reducir ruido en la salida
            '--no-playlist',  # No descargar playlists, solo el video/canción específico
            '--playlist-end', '1',  # Si es una playlist, solo descargar el primer elemento
        ]
        
        if is_audio:
            # Usar el formato seleccionado por el usuario, o mp3 por defecto
            audio_format = format.lower() if format else AppConstants.AUDIO_FORMAT
            
            if audio_format in ['mp3', 'wav', 'flac'] and ffmpeg_available:
                # Formatos que requieren conversión con ffmpeg
                arguments.extend([
                    '--extract-audio',
                    '--audio-format',
                    audio_format,
                    '--audio-quality',
                    '0'  # Mejor calidad
                ])
            elif audio_format in ['mp3', 'wav', 'flac'] and not ffmpeg_available:
                # Si no hay ffmpeg pero se solicita un formato que lo requiere, usar m4a como fallback
                arguments[arguments.index('-f') + 1] = 'bestaudio[ext=m4a]/bestaudio/best'
                output_template_m4a = output_template.replace(self.EXT_PATTERN, '.m4a')
                arguments[arguments.index('-o') + 1] = output_template_m4a
            else:
                # Formatos que no requieren conversión (m4a, opus)
                arguments[arguments.index('-f') + 1] = f'bestaudio[ext={audio_format}]/bestaudio/best'
                output_template_format = output_template.replace(self.EXT_PATTERN, f'.{audio_format}')
                arguments[arguments.index('-o') + 1] = output_template_format
        else:
            # Video: usar el formato seleccionado
            video_format = format.lower() if format else AppConstants.VIDEO_FORMAT
            if video_format != 'mp4':
                # Para formatos específicos, ajustar el selector de formato
                arguments[arguments.index('-f') + 1] = f'best[ext={video_format}]/best'
                output_template_format = output_template.replace(self.EXT_PATTERN, f'.{video_format}')
                arguments[arguments.index('-o') + 1] = output_template_format
        
        return arguments
    
    def _extract_downloaded_filename(self, stdout_output: str, output_path: str) -> Optional[str]:
        """Extrae el nombre del archivo descargado de la salida de yt-dlp"""
        try:
            import os
            import re
            
            # Buscar patrones comunes en la salida de yt-dlp
            # yt-dlp suele mostrar: "[download] Destination: filename.ext"
            patterns = [
                r'\[download\]\s+Destination:\s+(.+)',
                r'\[download\]\s+(.+)\s+has already been downloaded',
                r'\[ExtractAudio\]\s+Destination:\s+(.+)',
            ]
            
            for pattern in patterns:
                match = re.search(pattern, stdout_output)
                if match:
                    file_path = match.group(1).strip()
                    if os.path.exists(file_path):
                        return file_path
            
            # Si no encontramos en la salida, buscar el archivo más reciente en el directorio
            if os.path.exists(output_path):
                files = [f for f in os.listdir(output_path) if os.path.isfile(os.path.join(output_path, f))]
                if files:
                    # Ordenar por fecha de modificación (más reciente primero)
                    files.sort(key=lambda f: os.path.getmtime(os.path.join(output_path, f)), reverse=True)
                    return os.path.join(output_path, files[0])
            
            return None
        except Exception:
            return None

