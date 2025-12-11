import os
import tkinter
import customtkinter as ctk  # type: ignore[reportMissingImports]
from tkinter import Canvas
from PIL import Image, ImageTk


class SplashScreen(ctk.CTk):
    """Pantalla de inicio con animación del logo"""
    
    def __init__(self, on_complete_callback):
        super().__init__()
        self.on_complete = on_complete_callback
        
        # Configurar ventana splash
        self.title("CromaBone")
        self.geometry("400x400")
        self.overrideredirect(True)  # Sin barra de título
        
        # Centrar ventana
        self.center_window()
        
        # Configurar fondo
        ctk.set_appearance_mode("light")
        try:
            bg_color = ctk.ThemeManager.theme["CTkFrame"]["fg_color"][0]
        except (KeyError, AttributeError, TypeError):
            bg_color = "#ffffff"
        
        self.configure(fg_color=bg_color)
        
        # Canvas para el logo
        self.canvas = Canvas(
            self,
            width=400,
            height=400,
            bg=bg_color,
            highlightthickness=0
        )
        self.canvas.pack(fill="both", expand=True)
        
        # Cargar logo
        self.logo_image = None
        self.logo_photo = None
        self.photo_references = []  # Lista para mantener referencias de imágenes
        self.current_photo = None  # Referencia actual de la imagen
        self.last_image_size = (0, 0)  # Tamaño de la última imagen creada
        self.load_logo()
        
        # Variables de animación
        self.animation_step = 0
        self.target_x = 0
        self.target_y = 0
        self.target_size = 50  # Tamaño final del logo en el título
        self.main_window = None  # Referencia a la ventana principal
        self.animation_id = None  # ID del callback de animación
        self.is_destroyed = False  # Flag para saber si la ventana fue destruida
        
        # Iniciar animación
        self.animation_id = self.after(1500, self.start_minimize_animation)  # Esperar 1.5 segundos
    
    def set_main_window(self, main_window):
        """Establece la referencia a la ventana principal"""
        self.main_window = main_window
    
    def center_window(self):
        """Centra la ventana en la pantalla"""
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f"{width}x{height}+{x}+{y}")
    
    def load_logo(self):
        """Carga la imagen del logo"""
        try:
            logo_path = os.path.normpath(
                os.path.join(os.path.dirname(__file__), '..', 'resources', 'logo-transparente.png')
            )
            if not os.path.exists(logo_path):
                logo_path = os.path.normpath(
                    os.path.join(os.path.dirname(__file__), '..', 'resources', 'logo.PNG')
                )
            
            if os.path.exists(logo_path):
                img = Image.open(logo_path)
                # Guardar la imagen PIL original (sin redimensionar)
                self.logo_image = img.copy()
                # Tamaño inicial grande para mostrar
                display_img = img.resize((300, 300), Image.Resampling.LANCZOS)
                self.logo_photo = ImageTk.PhotoImage(display_img)
                
                # Inicializar lista si no existe
                if not hasattr(self, 'photo_references'):
                    self.photo_references = []
                self.photo_references.append(self.logo_photo)  # Mantener referencia
                
                # Dibujar logo centrado y mantener referencias
                image_id = self.canvas.create_image(200, 200, image=self.logo_photo, anchor='center')
                setattr(self.canvas, 'image_ref', self.logo_photo)
                setattr(self.canvas, 'image_id', image_id)
                setattr(self.canvas, 'photo', self.logo_photo)
                setattr(self.canvas, 'img', self.logo_photo)
                # Referencias adicionales
                self.img_ref = self.logo_photo
                self._img_ref = self.logo_photo
        except Exception:
            # Silenciar error, no es crítico
            pass
    
    def start_minimize_animation(self):
        """Inicia la animación de minimización hacia el título"""
        if self.main_window:
            # Mostrar la ventana principal para poder calcular posiciones
            self.main_window.deiconify()
            self.main_window.update_idletasks()
            
            # Obtener posición del título en la ventana principal
            try:
                target_x, target_y = self.main_window.get_title_position()
                self.target_x = target_x - (self.target_size // 2)
                self.target_y = target_y - (self.target_size // 2)
            except Exception as e:
                print(f"Error calculando posición: {e}")
                # Fallback: esquina superior derecha
                screen_width = self.winfo_screenwidth()
                self.target_x = screen_width - self.target_size - 20
                self.target_y = 20
        else:
            # Fallback: esquina superior derecha si no hay ventana principal
            screen_width = self.winfo_screenwidth()
            self.target_x = screen_width - self.target_size - 20
            self.target_y = 20
        
        # Iniciar animación
        self.animate_to_corner()
    
    def _calculate_animation_values(self) -> "tuple[int, int, int, int]":
        """Calcula los valores de tamaño y posición para la animación"""
        steps = 30  # Número de pasos de animación
        step = self.animation_step / steps
        
        # Interpolación suave (ease-out)
        ease_step = 1 - (1 - step) ** 3
        
        # Calcular tamaño intermedio
        start_size = 400
        new_width = int(start_size - (start_size - self.target_size) * ease_step)
        new_height = new_width  # Mantener aspecto cuadrado
        
        # Calcular posición intermedia
        start_x = (self.winfo_screenwidth() // 2) - (start_size // 2)
        start_y = (self.winfo_screenheight() // 2) - (start_size // 2)
        
        new_x = int(start_x + (self.target_x - start_x) * ease_step)
        new_y = int(start_y + (self.target_y - start_y) * ease_step)
        
        return new_width, new_height, new_x, new_y
    
    def _update_canvas_image(self, new_width: int, new_height: int):
        """Actualiza la imagen en el canvas"""
        if not (self.logo_image and new_width > 0 and new_height > 0):
            return
        
        try:
            # Solo actualizar la imagen en momentos clave (inicio, algunos puntos intermedios, final)
            key_frames = [1, 5, 10, 15, 20, 25, 29, 30]
            needs_update = (self.animation_step in key_frames or 
                           not hasattr(self.canvas, 'image_id') or
                           self.animation_step == 0)
            
            if needs_update:
                self._create_new_canvas_image(new_width, new_height)
            else:
                self._update_existing_image_position(new_width, new_height)
        except Exception:
            # Silenciar errores durante la animación para no saturar la consola
            pass
    
    def _create_new_canvas_image(self, new_width: int, new_height: int):
        """Crea una nueva imagen en el canvas"""
        if self.logo_image is None:
            return
        
        # Limpiar canvas
        self.canvas.delete("all")
        
        # Redimensionar imagen
        resized_img = self.logo_image.resize((new_width, new_height), Image.Resampling.LANCZOS)
        new_photo = ImageTk.PhotoImage(resized_img)
        
        # Actualizar tamaño recordado
        self.last_image_size = (new_width, new_height)
        
        # Mantener referencias en múltiples lugares (crítico para evitar garbage collection)
        if not hasattr(self, 'photo_references'):
            self.photo_references = []
        self.photo_references.clear()
        self.photo_references.append(new_photo)
        self.current_photo = new_photo
        self.logo_photo = new_photo
        
        # Guardar referencia en el canvas (múltiples atributos)
        setattr(self.canvas, 'current_image', new_photo)
        setattr(self.canvas, 'image_ref', new_photo)
        setattr(self.canvas, 'photo', new_photo)
        setattr(self.canvas, 'img', new_photo)
        
        # Crear imagen en el canvas
        image_id = self.canvas.create_image(new_width // 2, new_height // 2, image=new_photo, anchor='center')
        setattr(self.canvas, 'image_id', image_id)
        
        # Referencias adicionales en la instancia (múltiples para asegurar)
        self.img_ref = new_photo
        self._photo_ref = new_photo
        self._img = new_photo
        self._current_img = new_photo
    
    def _update_existing_image_position(self, new_width: int, new_height: int):
        """Actualiza la posición de la imagen existente en el canvas"""
        image_id = getattr(self.canvas, 'image_id', None)
        if image_id:
            try:
                self.canvas.coords(image_id, new_width // 2, new_height // 2)
            except (AttributeError, RuntimeError, tkinter.TclError):
                pass
    
    def _schedule_next_animation_step(self):
        """Programa el siguiente paso de la animación"""
        steps = 30
        if self.animation_step <= steps:
            # Continuar animación
            try:
                if self.winfo_exists():
                    self.animation_id = self.after(20, self.animate_to_corner)  # ~50 FPS
            except (AttributeError, RuntimeError, tkinter.TclError):
                self.is_destroyed = True
        else:
            # Animación completada
            try:
                if self.winfo_exists():
                    self.animation_id = self.after(300, self.complete_animation)
            except (AttributeError, RuntimeError, tkinter.TclError):
                self.is_destroyed = True
    
    def animate_to_corner(self):
        """Anima el logo hacia la esquina"""
        # Verificar si la ventana fue destruida
        if self.is_destroyed:
            return
        
        try:
            # Verificar que la ventana existe antes de continuar
            _ = self.winfo_width()
        except (AttributeError, RuntimeError, tkinter.TclError):
            self.is_destroyed = True
            return
        
        # Calcular valores de animación
        new_width, new_height, new_x, new_y = self._calculate_animation_values()
        
        # Actualizar ventana
        self.geometry(f"{new_width}x{new_height}+{new_x}+{new_y}")
        
        # Actualizar logo en el canvas
        self._update_canvas_image(new_width, new_height)
        
        self.animation_step += 1
        
        if self.is_destroyed:
            return
        
        self._schedule_next_animation_step()
    
    def complete_animation(self):
        """Completa la animación y llama al callback"""
        try:
            # Transferir el logo a la ventana principal antes de ocultar
            if self.main_window and self.logo_image:
                try:
                    # Usar after para asegurar ejecución en hilo principal de tkinter
                    self.after(0, lambda: self._transfer_logo())
                except Exception as e:
                    print(f"Error transfiriendo logo: {e}")
            
            # Ocultar el splash después de un breve momento
            self.after(300, self.safe_destroy)
        except Exception as e:
            print(f"Error en complete_animation: {e}")
            self.safe_destroy()
    
    def _transfer_logo(self):
        """Transfiere el logo a la ventana principal"""
        try:
            if self.main_window and self.logo_image:
                # Verificar que la ventana principal aún existe
                if hasattr(self.main_window, 'winfo_exists'):
                    try:
                        if self.main_window.winfo_exists():
                            self.main_window.set_title_logo(self.logo_image)
                            self.main_window.lift()
                            self.main_window.focus_force()
                    except (AttributeError, RuntimeError, tkinter.TclError):
                        pass  # Ventana ya fue destruida
        except Exception:
            # Silenciar error, no es crítico
            pass
    
    def safe_destroy(self):
        """Destruye la ventana de forma segura cancelando callbacks"""
        self.is_destroyed = True
        try:
            # Cancelar cualquier callback pendiente
            if hasattr(self, 'animation_id') and self.animation_id:
                try:
                    self.after_cancel(self.animation_id)
                except (AttributeError, RuntimeError, tkinter.TclError):
                    pass
            # Destruir la ventana
            if hasattr(self, 'winfo_exists') and self.winfo_exists():
                self.destroy()
        except (AttributeError, RuntimeError, tkinter.TclError):
            pass
    
    def run(self):
        """Inicia la aplicación splash"""
        self.mainloop()

