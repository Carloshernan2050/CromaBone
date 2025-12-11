import asyncio
import threading
import os
from typing import Optional
import customtkinter as ctk  # type: ignore[reportMissingImports]
from tkinter import messagebox, Canvas
from PIL import Image, ImageTk
from controllers.download_controller import DownloadController
from models.download_model import DownloadModel


class DownloadView(ctk.CTk):
    """Vista principal usando CustomTkinter"""
    
    LOGO_FILENAME = 'logo-transparente.png'
    
    def __init__(self, controller: DownloadController):
        super().__init__()
        self.controller = controller
        self.controller.set_on_model_changed(self.on_model_changed)
        
        # Configurar ventana
        self.title("CromaBone")
        self.geometry("600x500")
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")
        
        # Establecer icono de la ventana
        self.set_window_icon()
        
        # Variables
        self.url_var = ctk.StringVar()
        self.status_var = ctk.StringVar(value="")
        self.selected_audio_format = ctk.StringVar(value="mp3")
        self.selected_video_format = ctk.StringVar(value="mp4")
        
        # Variables para el logo
        self.logo_progress_percentage = 0.0
        self.animation_running = False
        self.animation_task = None
        
        # Frame para splash (logo inicial)
        self.splash_frame = None
        self.main_interface_frame = None
        self.splash_logo_label = None
        self.splash_logo_image = None  # Imagen PIL original
        
        self.build_ui()
        
        # Mostrar splash primero, luego interfaz después de 2 segundos
        self.show_splash_first()
    
    def build_ui(self):
        """Construye la interfaz de usuario"""
        # Frame para splash (logo inicial) - se muestra primero
        self.splash_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.splash_frame.pack(fill="both", expand=True)
        self.build_splash_ui()
        
        # Frame principal de la interfaz - completamente oculto inicialmente
        self.main_interface_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.main_interface_frame.pack(fill="both", expand=True)
        self.build_main_interface()
        # Ocultar completamente la interfaz hasta que termine el fade del splash
        self.main_interface_frame.pack_forget()
    
    def set_window_icon(self):
        """Establece el icono de la ventana usando logo-transparente.png"""
        try:
            # Cargar el logo como icono de la ventana
            logo_path = os.path.abspath(
                os.path.join(os.path.dirname(__file__), '..', 'resources', self.LOGO_FILENAME)
            )
            print(f"[DEBUG] Icono - Ruta del logo: {logo_path}")
            print(f"[DEBUG] Icono - Archivo existe: {os.path.exists(logo_path)}")
            
            if os.path.exists(logo_path):
                # Verificar hash del archivo
                import hashlib
                with open(logo_path, 'rb') as f:
                    file_content = f.read()
                    file_hash = hashlib.md5(file_content).hexdigest()
                print(f"[DEBUG] Icono - Hash MD5 del archivo: {file_hash}")
                print(f"[DEBUG] Icono - Tamaño del archivo: {os.path.getsize(logo_path)} bytes")
                
                # Usar iconphoto para establecer el icono (compatible con PNG en Windows)
                # Forzar recarga del archivo sin caché
                with open(logo_path, 'rb') as f:
                    img = Image.open(f)
                    img.load()  # Forzar carga completa
                
                # Forzar recarga más agresiva
                if hasattr(img, 'close'):
                    img.close()
                del img
                import gc
                gc.collect()
                
                # Volver a cargar desde cero
                with open(logo_path, 'rb') as f:
                    img = Image.open(f)
                    img.load()  # Forzar carga completa
                
                # Redimensionar a tamaño de icono típico (64x64 o 32x32)
                # Intentar múltiples tamaños para mejor compatibilidad
                for size in [64, 32, 48]:
                    try:
                        resized_img = img.resize((size, size), Image.Resampling.LANCZOS)
                        photo = ImageTk.PhotoImage(resized_img)
                        self.iconphoto(False, photo)
                        # Guardar referencia para evitar garbage collection
                        self.icon_image = photo
                        break
                    except Exception:
                        continue
            else:
                print(f"Logo no encontrado en: {logo_path}")
        except Exception as e:
            print(f"Error estableciendo icono de ventana: {e}")
    
    def build_splash_ui(self):
        """Construye la UI del splash (solo logo)"""
        # Frame centrado para el logo
        center_frame = ctk.CTkFrame(self.splash_frame, fg_color="transparent")
        center_frame.pack(expand=True)
        
        # Cargar y mostrar logo grande
        try:
            logo_path = os.path.abspath(
                os.path.join(os.path.dirname(__file__), '..', 'resources', self.LOGO_FILENAME)
            )
            print(f"[DEBUG] Splash - Ruta del logo: {logo_path}")
            print(f"[DEBUG] Splash - Archivo existe: {os.path.exists(logo_path)}")
            
            if os.path.exists(logo_path):
                # Verificar hash del archivo
                import hashlib
                with open(logo_path, 'rb') as f:
                    file_content = f.read()
                    file_hash = hashlib.md5(file_content).hexdigest()
                print(f"[DEBUG] Splash - Hash MD5 del archivo: {file_hash}")
                print(f"[DEBUG] Splash - Tamaño del archivo: {os.path.getsize(logo_path)} bytes")
                
                # Forzar recarga del archivo sin caché
                with open(logo_path, 'rb') as f:
                    img = Image.open(f)
                    img.load()  # Forzar carga completa
                
                # Forzar recarga más agresiva
                if hasattr(img, 'close'):
                    img.close()
                del img
                import gc
                gc.collect()
                
                # Volver a cargar desde cero
                with open(logo_path, 'rb') as f:
                    img = Image.open(f)
                    img.load()  # Forzar carga completa
                
                print(f"[DEBUG] Splash - Logo cargado exitosamente: {self.LOGO_FILENAME}")
                # Guardar imagen original para animación de opacidad
                self.splash_logo_image = img.copy()
                img = img.resize((300, 300), Image.Resampling.LANCZOS)
                ctk_image = ctk.CTkImage(light_image=img, dark_image=img, size=(300, 300))
                
                self.splash_logo_label = ctk.CTkLabel(
                    center_frame,
                    image=ctk_image,
                    text=""
                )
                self.splash_logo_label.pack()
            else:
                # Si no hay logo, mostrar texto
                text_label = ctk.CTkLabel(
                    center_frame,
                    text="CromaBone",
                    font=ctk.CTkFont(size=48, weight="bold")
                )
                text_label.pack()
        except Exception:
            # Si hay error, mostrar texto
            text_label = ctk.CTkLabel(
                center_frame,
                text="CromaBone",
                font=ctk.CTkFont(size=48, weight="bold")
            )
            text_label.pack()
    
    def build_main_interface(self):
        """Construye la interfaz principal"""
        # Frame principal
        main_frame = ctk.CTkFrame(self.main_interface_frame)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Frame para el título con logo al lado
        self.title_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        self.title_frame.pack(pady=(20, 30))
        
        # Frame horizontal para título y logo
        self.title_container = ctk.CTkFrame(self.title_frame, fg_color="transparent")
        self.title_container.pack()
        
        # Texto "CromaBone"
        self.title_label = ctk.CTkLabel(
            self.title_container,
            text="CromaBone",
            font=ctk.CTkFont(size=32, weight="bold")
        )
        self.title_label.pack(side="left", padx=(0, 10))
        
        # Logo al lado del título (usando CTkImage - más robusto)
        self.title_logo_label = None
        self.logo_opacity = 0.0  # Para animación fade-in
        self.load_and_show_logo()
        
        # Campo de URL
        url_label = ctk.CTkLabel(
            main_frame,
            text="URL del video/música:",
            font=ctk.CTkFont(size=14)
        )
        url_label.pack(anchor="w", pady=(0, 5))
        
        self.url_field = ctk.CTkEntry(
            main_frame,
            placeholder_text="Pega el enlace aquí",
            textvariable=self.url_var,
            height=40,
            font=ctk.CTkFont(size=12)
        )
        self.url_field.pack(fill="x", pady=(0, 10))
        self.url_field.bind("<KeyRelease>", self.on_url_changed)
        self.url_field.bind("<Return>", lambda e: self.on_url_changed(e))
        
        # Botón pegar
        paste_btn = ctk.CTkButton(
            main_frame,
            text="📋 Pegar desde portapapeles",
            command=self.paste_from_clipboard,
            height=35,
            font=ctk.CTkFont(size=12)
        )
        paste_btn.pack(fill="x", pady=(0, 15))
        
        # Frame para opciones de descarga
        download_options_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        download_options_frame.pack(fill="x", pady=(0, 15))
        
        # Frame para Audio
        audio_frame = ctk.CTkFrame(download_options_frame, fg_color="transparent")
        audio_frame.pack(fill="x", pady=(0, 10))
        
        audio_label = ctk.CTkLabel(
            audio_frame,
            text="🎵 Descargar Audio:",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        audio_label.pack(anchor="w", pady=(0, 5))
        
        audio_options_frame = ctk.CTkFrame(audio_frame, fg_color="transparent")
        audio_options_frame.pack(fill="x")
        
        # Botón descargar audio
        audio_btn = ctk.CTkButton(
            audio_options_frame,
            text="Descargar",
            command=self.start_download_audio,
            height=35,
            font=ctk.CTkFont(size=13, weight="bold"),
            fg_color="#9b59b6",
            hover_color="#8e44ad",
            width=120
        )
        audio_btn.pack(side="left", padx=(0, 10))
        
        # Menú desplegable de formatos de audio
        audio_format_menu = ctk.CTkOptionMenu(
            audio_options_frame,
            values=["mp3", "m4a", "opus", "wav", "flac"],
            variable=self.selected_audio_format,
            font=ctk.CTkFont(size=12),
            width=150
        )
        audio_format_menu.pack(side="left")
        
        # Frame para Video
        video_frame = ctk.CTkFrame(download_options_frame, fg_color="transparent")
        video_frame.pack(fill="x")
        
        video_label = ctk.CTkLabel(
            video_frame,
            text="🎬 Descargar Video:",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        video_label.pack(anchor="w", pady=(0, 5))
        
        video_options_frame = ctk.CTkFrame(video_frame, fg_color="transparent")
        video_options_frame.pack(fill="x")
        
        # Botón descargar video
        video_btn = ctk.CTkButton(
            video_options_frame,
            text="Descargar",
            command=self.start_download_video,
            height=35,
            font=ctk.CTkFont(size=13, weight="bold"),
            fg_color="#3498db",
            hover_color="#2980b9",
            width=120
        )
        video_btn.pack(side="left", padx=(0, 10))
        
        # Menú desplegable de formatos de video
        video_format_menu = ctk.CTkOptionMenu(
            video_options_frame,
            values=["mp4", "webm", "mkv", "avi"],
            variable=self.selected_video_format,
            font=ctk.CTkFont(size=12),
            width=150
        )
        video_format_menu.pack(side="left")
        
        # Frame para el logo animado (barra de progreso)
        self.logo_progress_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        self.logo_progress_frame.pack(pady=(15, 10))
        self.logo_progress_frame.pack_forget()  # Ocultar inicialmente
        
        # Canvas para el logo con animación de carga
        # Obtener color de fondo del tema
        try:
            bg_color = ctk.ThemeManager.theme["CTkFrame"]["fg_color"][1] if ctk.get_appearance_mode() == "dark" else ctk.ThemeManager.theme["CTkFrame"]["fg_color"][0]
        except (KeyError, AttributeError, TypeError):
            bg_color = "#ffffff"
        
        self.logo_canvas = Canvas(
            self.logo_progress_frame,
            width=200,
            height=200,
            bg=bg_color,
            highlightthickness=0
        )
        self.logo_canvas.pack()
        
        # Label de estado
        self.status_label = ctk.CTkLabel(
            main_frame,
            textvariable=self.status_var,
            font=ctk.CTkFont(size=12),
            text_color="gray",
            wraplength=550
        )
        self.status_label.pack(pady=(10, 0))
    
    def on_url_changed(self, event=None):
        """Callback cuando cambia la URL"""
        url = self.url_var.get()
        self.controller.update_url(url)
    
    def paste_from_clipboard(self):
        """Pega desde el portapapeles"""
        try:
            # CustomTkinter hereda de tkinter, así que podemos usar clipboard_get
            clipboard_text = self.clipboard_get()
            if clipboard_text and clipboard_text.strip():
                self.url_var.set(clipboard_text.strip())
                self.controller.update_url(clipboard_text.strip())
        except Exception as e:
            self.show_error(f'Error al pegar: {str(e)}')
    
    def start_download_audio(self):
        """Inicia la descarga de audio"""
        format_selected = self.selected_audio_format.get()
        self._start_download(lambda: self.controller.download_audio(format_selected))
    
    def start_download_video(self):
        """Inicia la descarga de video"""
        format_selected = self.selected_video_format.get()
        self._start_download(lambda: self.controller.download_video(format_selected))
    
    def _start_download(self, download_func):
        """Ejecuta la descarga en un hilo separado"""
        def run_download():
            try:
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                loop.run_until_complete(download_func())
            except Exception as e:
                self.after(0, lambda: self.show_error(f'Error: {str(e)}'))
        
        thread = threading.Thread(target=run_download, daemon=True)
        thread.start()
    
    def on_model_changed(self, model: DownloadModel):
        """Callback cuando el modelo cambia"""
        # Actualizar UI en el hilo principal
        self.after(0, lambda: self.update_ui(model))
    
    def _update_status_message(self, model: DownloadModel):
        """Actualiza el mensaje de estado y su color"""
        if model.message:
            self.status_var.set(model.message)
            
            # Color según estado
            if model.has_error:
                self.status_label.configure(text_color="red")
            elif model.is_completed:
                self.status_label.configure(text_color="green")
            else:
                self.status_label.configure(text_color="gray")
    
    def _handle_downloading_state(self, model: DownloadModel):
        """Maneja el estado de descarga en progreso"""
        if not self.logo_progress_frame.winfo_viewable():
            self.logo_progress_frame.pack(pady=(15, 10), before=self.status_label)
            self.start_logo_animation()
        # Actualizar progreso del logo si hay un valor específico
        if model.progress is not None:
            self.logo_progress_percentage = model.progress
            self.update_logo_progress(model.progress)
    
    def _handle_completed_state(self, model: DownloadModel):
        """Maneja el estado de descarga completada"""
        if self.logo_progress_frame.winfo_viewable():
            self.stop_logo_animation()
            self.logo_progress_percentage = 100.0
            self.update_logo_progress(100.0)
            # Mantener visible por un momento antes de ocultar
            self.after(2000, lambda: self.logo_progress_frame.pack_forget() if self.logo_progress_frame.winfo_viewable() else None)
        message = model.message or "Descarga completada"
        self.show_success_dialog(message, model.file_path)
    
    def _handle_idle_state(self):
        """Maneja el estado inactivo"""
        self.stop_logo_animation()
        if self.logo_progress_frame.winfo_viewable():
            self.logo_progress_frame.pack_forget()
        self.logo_progress_percentage = 0.0
        self.update_logo_progress(0.0)
    
    def update_ui(self, model: DownloadModel):
        """Actualiza la UI según el modelo"""
        self._update_status_message(model)
        
        # Mostrar/ocultar logo animado (barra de progreso)
        if model.is_downloading:
            self._handle_downloading_state(model)
        elif model.is_completed:
            self._handle_completed_state(model)
        else:
            self._handle_idle_state()
    
    def show_success_dialog(self, message: str, file_path: Optional[str]):
        """Muestra mensaje de éxito"""
        full_message = f"{message}\n\nUbicación: {file_path}" if file_path else message
        messagebox.showinfo("¡Descarga completada!", full_message)
    
    def show_error(self, message: str):
        """Muestra mensaje de error"""
        messagebox.showerror("Error", message)
    
    
    def update_logo_progress(self, percentage: float):
        """Actualiza la animación del logo de abajo hacia arriba"""
        if self.logo_canvas is None:
            return
        
        # Actualizar color de fondo si cambió el tema
        try:
            bg_color = ctk.ThemeManager.theme["CTkFrame"]["fg_color"][1] if ctk.get_appearance_mode() == "dark" else ctk.ThemeManager.theme["CTkFrame"]["fg_color"][0]
            self.logo_canvas.config(bg=bg_color)
        except (KeyError, AttributeError, TypeError):
            pass
        
        self.logo_progress_percentage = max(0.0, min(100.0, percentage))
        
        # Limpiar canvas
        self.logo_canvas.delete("all")
        
        # Dimensiones
        canvas_width = 200
        canvas_height = 200
        
        if self.logo_progress_percentage <= 0:
            return
        
        try:
            # Cargar la imagen original
            logo_path = os.path.abspath(
                os.path.join(os.path.dirname(__file__), '..', 'resources', self.LOGO_FILENAME)
            )
            print(f"[DEBUG] Progress - Ruta del logo: {logo_path}")
            
            if not os.path.exists(logo_path):
                print("[DEBUG] Progress - Logo no encontrado")
                return
            
            # Cargar y redimensionar imagen - forzar recarga sin caché
            with open(logo_path, 'rb') as f:
                img_pil = Image.open(f)
                img_pil.load()  # Forzar carga completa
            img_pil.thumbnail((200, 200), Image.Resampling.LANCZOS)
            
            # Calcular la altura visible basada en el porcentaje
            visible_height = int((self.logo_progress_percentage / 100.0) * img_pil.height)
            
            if visible_height > 0:
                # Recortar solo la parte inferior según el progreso (de abajo hacia arriba)
                crop_top = img_pil.height - visible_height
                cropped_img = img_pil.crop((0, crop_top, img_pil.width, img_pil.height))
                
                # Convertir a PhotoImage
                partial_image = ImageTk.PhotoImage(cropped_img)
                
                # Dibujar en el canvas desde abajo
                x_center = canvas_width // 2
                y_bottom = canvas_height
                
                self.logo_canvas.create_image(
                    x_center,
                    y_bottom,
                    image=partial_image,
                    anchor='s'  # Anclar desde el sur (abajo)
                )
                
                # Guardar referencia para evitar garbage collection
                setattr(self.logo_canvas, 'partial_image', partial_image)
        except Exception as e:
            print(f"Error actualizando logo: {e}")
    
    def start_logo_animation(self):
        """Inicia la animación del logo"""
        if self.animation_running:
            return
        
        self.animation_running = True
        self._animate_logo()
    
    def stop_logo_animation(self):
        """Detiene la animación del logo"""
        self.animation_running = False
        if self.animation_task:
            self.after_cancel(self.animation_task)
            self.animation_task = None
    
    def _animate_logo(self):
        """Anima el logo gradualmente"""
        if not self.animation_running:
            return
        
        # Incrementar progreso gradualmente hasta 95% (dejamos 5% para cuando termine)
        if self.logo_progress_percentage < 95.0:
            self.logo_progress_percentage += 1.5  # Incremento suave
            if self.logo_progress_percentage > 95.0:
                self.logo_progress_percentage = 95.0
            self.update_logo_progress(self.logo_progress_percentage)
        
        # Continuar animación cada 50ms
        self.animation_task = self.after(50, self._animate_logo)
    
    def load_and_show_logo(self):
        """Carga y muestra el logo con animación fade-in"""
        try:
            # Buscar el logo
            logo_path = os.path.abspath(
                os.path.join(os.path.dirname(__file__), '..', 'resources', self.LOGO_FILENAME)
            )
            print(f"[DEBUG] Title Logo - Ruta del logo: {logo_path}")
            print(f"[DEBUG] Title Logo - Archivo existe: {os.path.exists(logo_path)}")
            
            if os.path.exists(logo_path):
                # Verificar hash del archivo para confirmar que es el correcto
                import hashlib
                with open(logo_path, 'rb') as f:
                    file_content = f.read()
                    file_hash = hashlib.md5(file_content).hexdigest()
                print(f"[DEBUG] Title Logo - Hash MD5 del archivo: {file_hash}")
                print(f"[DEBUG] Title Logo - Tamaño del archivo: {os.path.getsize(logo_path)} bytes")
                
                # Cargar imagen con PIL - forzar recarga sin caché
                with open(logo_path, 'rb') as f:
                    img = Image.open(f)
                    img.load()  # Forzar carga completa
                
                # Forzar recarga más agresiva: cerrar y reabrir
                if hasattr(img, 'close'):
                    img.close()
                del img
                import gc
                gc.collect()
                
                # Volver a cargar desde cero
                with open(logo_path, 'rb') as f:
                    img = Image.open(f)
                    img.load()  # Forzar carga completa
                
                print(f"[DEBUG] Title Logo - Logo cargado exitosamente: {self.LOGO_FILENAME}")
                print(f"[DEBUG] Title Logo - Tamaño imagen: {img.size}, Modo: {img.mode}")
                print(f"[DEBUG] Title Logo - Ruta completa: {logo_path}")
                img = img.resize((50, 50), Image.Resampling.LANCZOS)
                
                # Crear CTkImage (más robusto que PhotoImage)
                ctk_image = ctk.CTkImage(light_image=img, dark_image=img, size=(50, 50))
                
                # Crear label para el logo
                self.title_logo_label = ctk.CTkLabel(
                    self.title_container,
                    image=ctk_image,
                    text=""  # Sin texto
                )
                self.title_logo_label.pack(side="left")
                
                # Iniciar animación fade-in
                self.start_logo_fade_in()
            else:
                print("Logo no encontrado en resources/")
        except Exception as e:
            print(f"Error cargando logo: {e}")
    
    def show_splash_first(self):
        """Muestra primero el splash, luego la interfaz después de 2 segundos con fade"""
        # Después de 2 segundos, iniciar animación de desvanecimiento
        self.after(2000, self.start_fade_transition)
    
    def start_fade_transition(self):
        """Inicia la animación de desvanecimiento del splash"""
        # NO mostrar la interfaz todavía, solo iniciar el fade del splash
        # Iniciar animación de fade
        self.fade_step = 0
        self.animate_fade()
    
    def animate_fade(self):
        """Anima el desvanecimiento del splash (solo opacidad, sin cambiar tamaño)"""
        steps = 25  # Número de pasos para la animación
        step = self.fade_step / steps
        
        # Calcular opacidad con easing suave (ease-in-out)
        t = step
        # Easing cubic ease-in-out
        if t < 0.5:
            ease = 4 * t * t * t
        else:
            ease = 1 - pow(-2 * t + 2, 3) / 2
        
        opacity = 1.0 - ease  # Opacidad del splash (1.0 = visible, 0.0 = invisible)
        
        # Aplicar efecto de opacidad al logo
        if self.splash_logo_label and self.splash_logo_image and opacity > 0:
            try:
                # Redimensionar imagen (mantener tamaño 300x300)
                img = self.splash_logo_image.resize((300, 300), Image.Resampling.LANCZOS)
                
                # Aplicar efecto de opacidad a la imagen
                if img.mode != 'RGBA':
                    img = img.convert('RGBA')
                
                # Ajustar canal alpha
                alpha_channel = img.split()[3]
                alpha_channel = alpha_channel.point(lambda p: int(p * opacity))
                img.putalpha(alpha_channel)
                
                # Crear CTkImage con opacidad aplicada
                ctk_image = ctk.CTkImage(light_image=img, dark_image=img, size=(300, 300))
                self.splash_logo_label.configure(image=ctk_image)
            except Exception:
                pass
        
        self.fade_step += 1
        
        if self.fade_step <= steps:
            # Continuar animación
            self.after(30, self.animate_fade)  # ~33 FPS
        else:
            # Animación completada - ocultar splash y mostrar interfaz
            if self.splash_frame:
                self.splash_frame.pack_forget()
            # Ahora mostrar la interfaz (después de que el splash se haya desvanecido completamente)
            if self.main_interface_frame:
                self.main_interface_frame.pack(fill="both", expand=True)
    
    def start_logo_fade_in(self):
        """Inicia la animación fade-in del logo (simplificada - solo mostrar)"""
        # El logo ya está visible, no necesitamos animación compleja
        # Si quieres animación, se puede agregar después
        pass
    
    
    def on_closing(self):
        """Maneja el evento de cierre de la ventana"""
        # Detener cualquier animación en curso
        self.stop_logo_animation()
        # Cerrar la aplicación
        self.quit()
        self.destroy()
    
    def run(self):
        """Inicia la aplicación"""
        # Configurar protocolo de cierre
        self.protocol("WM_DELETE_WINDOW", self.on_closing)
        self.mainloop()
