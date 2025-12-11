import os
import customtkinter as ctk
from PIL import Image


class SimpleSplash(ctk.CTk):
    """Splash screen simple que muestra solo el logo"""
    
    def __init__(self, on_complete_callback):
        super().__init__()
        self.on_complete = on_complete_callback
        
        # Configurar ventana splash
        self.title("CromaBone")
        self.geometry("500x500")
        self.overrideredirect(True)  # Sin barra de título
        
        # Centrar ventana
        self.center_window()
        
        # Configurar fondo
        ctk.set_appearance_mode("light")
        try:
            bg_color = ctk.ThemeManager.theme["CTkFrame"]["fg_color"][0]
        except:
            bg_color = "#ffffff"
        
        self.configure(fg_color=bg_color)
        
        # Frame para el logo
        logo_frame = ctk.CTkFrame(self, fg_color="transparent")
        logo_frame.pack(fill="both", expand=True)
        
        # Cargar y mostrar logo
        self.load_logo(logo_frame)
        
        # Después de 3 segundos, cerrar y mostrar la interfaz
        self.after(3000, self.complete_splash)
    
    def center_window(self):
        """Centra la ventana en la pantalla"""
        self.update_idletasks()
        width = 500
        height = 500
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f"{width}x{height}+{x}+{y}")
    
    def load_logo(self, parent_frame):
        """Carga y muestra el logo"""
        try:
            # Buscar el logo
            logo_path = os.path.normpath(
                os.path.join(os.path.dirname(__file__), '..', 'resources', 'logo-transparente.png')
            )
            if not os.path.exists(logo_path):
                logo_path = os.path.normpath(
                    os.path.join(os.path.dirname(__file__), '..', 'resources', 'logo.PNG')
                )
            
            if os.path.exists(logo_path):
                # Cargar imagen con PIL
                img = Image.open(logo_path)
                # Redimensionar a tamaño grande para el splash
                img = img.resize((300, 300), Image.Resampling.LANCZOS)
                
                # Crear CTkImage
                ctk_image = ctk.CTkImage(light_image=img, dark_image=img, size=(300, 300))
                
                # Mostrar logo centrado
                logo_label = ctk.CTkLabel(
                    parent_frame,
                    image=ctk_image,
                    text=""
                )
                logo_label.pack(expand=True)
            else:
                # Si no hay logo, mostrar texto
                text_label = ctk.CTkLabel(
                    parent_frame,
                    text="CromaBone",
                    font=ctk.CTkFont(size=48, weight="bold")
                )
                text_label.pack(expand=True)
        except Exception as e:
            # Si hay error, mostrar texto
            text_label = ctk.CTkLabel(
                parent_frame,
                text="CromaBone",
                font=ctk.CTkFont(size=48, weight="bold")
            )
            text_label.pack(expand=True)
    
    def complete_splash(self):
        """Completa el splash y llama al callback"""
        try:
            if self.on_complete:
                self.on_complete()
            self.destroy()
        except:
            self.destroy()
    
    def run(self):
        """Inicia el splash screen"""
        self.mainloop()

