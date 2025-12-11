# CromaBone

Aplicación multiplataforma para descargar música y video desde URLs, desarrollada en Python con CustomTkinter, siguiendo arquitectura MVC y principios SOLID.

## Características

- ✅ Descarga de audio en formato MP3
- ✅ Descarga de video en formato MP4
- ✅ Interfaz moderna con CustomTkinter (diseño moderno y elegante)
- ✅ Arquitectura MVC
- ✅ Principios SOLID aplicados
- ✅ Multiplataforma (Windows, Linux, macOS)

## Requisitos

- Python 3.8 o superior (probado con Python 3.14)
- yt-dlp (se instala automáticamente con las dependencias)

## Instalación

1. Clonar o descargar el proyecto

2. Instalar dependencias de Python:
```bash
pip install -r requirements.txt
```

Las dependencias incluyen:
- CustomTkinter (interfaz gráfica moderna)
- yt-dlp (descarga de contenido)
- plyer (acceso a funciones del sistema)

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
- yt-dlp se instala automáticamente como dependencia
- Compatible con Python 3.14 y versiones anteriores

## Licencia

Este proyecto es de código abierto.

