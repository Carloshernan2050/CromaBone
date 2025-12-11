# CromaBone

Aplicación multiplataforma para descargar música y video desde URLs, desarrollada en Python con KivyMD, siguiendo arquitectura MVC y principios SOLID.

## Características

- ✅ Descarga de audio en formato MP3
- ✅ Descarga de video en formato MP4
- ✅ Interfaz moderna con Material Design
- ✅ Arquitectura MVC
- ✅ Principios SOLID aplicados
- ✅ Multiplataforma (Windows, Linux, macOS, Android)

## Requisitos

- Python 3.8 o superior
- yt-dlp instalado en el sistema

## Instalación

1. Clonar o descargar el proyecto

2. Instalar dependencias de Python:
```bash
pip install -r requirements.txt
```

3. Instalar yt-dlp:
```bash
# Windows/Linux/macOS
pip install yt-dlp

# O desde el sitio oficial
# https://github.com/yt-dlp/yt-dlp
```

## Uso

1. Ejecutar la aplicación:
```bash
python main.py
```

2. Pegar o escribir la URL del video/música

3. Seleccionar "Descargar Audio (MP3)" o "Descargar Video (MP4)"

4. Esperar a que se complete la descarga

## Estructura del Proyecto

```
cromabone/
├── main.py                 # Punto de entrada
├── requirements.txt        # Dependencias
├── models/                 # Modelos de datos
├── views/                  # Vistas (UI)
├── controllers/            # Controladores
├── services/               # Servicios y lógica de negocio
│   └── interfaces/         # Interfaces (SOLID)
└── utils/                  # Utilidades
```

## Arquitectura

- **MVC**: Separación clara entre Modelo, Vista y Controlador
- **SOLID**: Todos los principios aplicados
  - Single Responsibility
  - Open/Closed
  - Liskov Substitution
  - Interface Segregation
  - Dependency Inversion

## Notas

- Los archivos se guardan en la carpeta de Descargas del sistema
- En Android se requieren permisos de almacenamiento
- yt-dlp debe estar instalado y accesible desde la línea de comandos

## Licencia

Este proyecto es de código abierto.

