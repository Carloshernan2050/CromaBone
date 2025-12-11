from urllib.parse import urlparse
from typing import Optional


class UrlValidator:
    @staticmethod
    def is_valid(url: Optional[str]) -> bool:
        if not url or not url.strip():
            return False
        
        try:
            result = urlparse(url)
            return all([result.scheme, result.netloc]) and \
                   result.scheme in ['http', 'https']
        except Exception:
            return False
    
    @staticmethod
    def get_validation_error(url: Optional[str]) -> Optional[str]:
        if not url or not url.strip():
            return 'Por favor, ingresa una URL'
        
        if not UrlValidator.is_valid(url):
            return 'URL inválida. Por favor, verifica el enlace'
        
        return None

