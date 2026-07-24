import customtkinter as ctk
from calculator import CalculatorPanel
from optimization import OptimizationPanel

# Configuración inicial de CustomTkinter
ctk.set_appearance_mode('dark')
ctk.set_default_color_theme('blue')

# 7. VENTANA PRINCIPAL (App)
# =====================================================================
class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title("Calculadora Científica y Suite de Optimización No Lineal")
        self.geometry("980x600")
        self.resizable(False, False)
        
        # Distribución de cuadrícula para la ventana principal
        # Columna 0: Calculadora (60%), Columna 1: Panel de Optimización (40%)
        self.grid_columnconfigure(0, weight=6, uniform="main_cols")
        self.grid_columnconfigure(1, weight=4, uniform="main_cols")
        self.grid_rowconfigure(0, weight=1)
        
        # Panel Calculadora (Izquierda)
        self.calculator_panel = CalculatorPanel(self, fg_color="transparent")
        self.calculator_panel.grid(row=0, column=0, padx=15, pady=15, sticky="nsew")
        
        # Panel Optimización (Derecha)
        self.opt_panel = OptimizationPanel(self, self, fg_color="#1a252f", corner_radius=15)
        self.opt_panel.grid(row=0, column=1, padx=15, pady=15, sticky="nsew")
        
        # Enlazar eventos de teclado para la calculadora
        self.bind("<Key>", self.keyboard_input)
        
    def keyboard_input(self, event):
        char = event.char
        if event.keysym == "BackSpace":
            self.calculator_panel.backspace()
        elif event.keysym == "Escape":
            self.calculator_panel.clear_display()
        elif char in "0123456789.+-*/()":
            self.calculator_panel.add_to_display(char)
        elif event.keysym == "Return" or char == "=":
            self.calculator_panel.calculate_result()


if __name__ == "__main__":
    app = App()
    app.mainloop()
