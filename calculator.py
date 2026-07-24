import tkinter as tk
import customtkinter as ctk
from sympy.parsing.sympy_parser import parse_expr

# 2. PANEL DE LA CALCULADORA TRADICIONAL
# =====================================================================
class CalculatorPanel(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        
        self.grid_columnconfigure((0, 1, 2, 3, 4), weight=1, uniform="calc_cols")
        self.grid_rowconfigure((1, 2, 3, 4, 5, 6), weight=1, uniform="calc_rows")
        self.grid_rowconfigure(0, weight=2)  # El display toma más espacio vertical
        
        # Display de la calculadora
        self.display_var = tk.StringVar(value="")
        self.display = ctk.CTkEntry(
            self, 
            textvariable=self.display_var, 
            font=("Consolas", 32), 
            justify="right", 
            fg_color="#121212", 
            border_color="#34495e", 
            text_color="#ffffff",
            height=70
        )
        self.display.grid(row=0, column=0, columnspan=5, padx=10, pady=15, sticky="nsew")
        
        # Estilos de botones
        num_style = {"fg_color": "#2c3e50", "hover_color": "#34495e", "text_color": "#ffffff", "font": ("Segoe UI", 18, "bold")}
        op_style = {"fg_color": "#2980b9", "hover_color": "#3498db", "text_color": "#ffffff", "font": ("Segoe UI", 18, "bold")}
        clear_style = {"fg_color": "#c0392b", "hover_color": "#e74c3c", "text_color": "#ffffff", "font": ("Segoe UI", 18, "bold")}
        equal_style = {"fg_color": "#27ae60", "hover_color": "#2ecc71", "text_color": "#ffffff", "font": ("Segoe UI", 18, "bold")}
        sci_style = {"fg_color": "#8e44ad", "hover_color": "#9b59b6", "text_color": "#ffffff", "font": ("Segoe UI", 16, "bold")}
        
        # Definición de botones y posiciones
        buttons = [
            # Fila 1
            ('sin', 1, 0, sci_style, lambda: self.add_to_display('sin(')),
            ('cos', 1, 1, sci_style, lambda: self.add_to_display('cos(')),
            ('tan', 1, 2, sci_style, lambda: self.add_to_display('tan(')),
            ('C', 1, 3, clear_style, self.clear_display),
            ('⌫', 1, 4, clear_style, self.backspace),
            # Fila 2
            ('√', 2, 0, sci_style, lambda: self.add_to_display('sqrt(')),
            ('(', 2, 1, op_style, lambda: self.add_to_display('(')),
            (')', 2, 2, op_style, lambda: self.add_to_display(')')),
            ('x²', 2, 3, sci_style, lambda: self.add_to_display('^2')),
            ('/', 2, 4, op_style, lambda: self.add_to_display('/')),
            # Fila 3
            ('x^y', 3, 0, sci_style, lambda: self.add_to_display('^')),
            ('7', 3, 1, num_style, lambda: self.add_to_display('7')),
            ('8', 3, 2, num_style, lambda: self.add_to_display('8')),
            ('9', 3, 3, num_style, lambda: self.add_to_display('9')),
            ('x', 3, 4, op_style, lambda: self.add_to_display('*')),
            # Fila 4
            ('log', 4, 0, sci_style, lambda: self.add_to_display('log(')),
            ('4', 4, 1, num_style, lambda: self.add_to_display('4')),
            ('5', 4, 2, num_style, lambda: self.add_to_display('5')),
            ('6', 4, 3, num_style, lambda: self.add_to_display('6')),
            ('-', 4, 4, op_style, lambda: self.add_to_display('-')),
            # Fila 5
            ('π', 5, 0, sci_style, lambda: self.add_to_display('pi')),
            ('1', 5, 1, num_style, lambda: self.add_to_display('1')),
            ('2', 5, 2, num_style, lambda: self.add_to_display('2')),
            ('3', 5, 3, num_style, lambda: self.add_to_display('3')),
            ('+', 5, 4, op_style, lambda: self.add_to_display('+')),
            # Fila 6
            ('e', 6, 0, sci_style, lambda: self.add_to_display('e')),
            ('0', 6, 1, num_style, lambda: self.add_to_display('0')),
            ('.', 6, 2, num_style, lambda: self.add_to_display('.')),
            ('=', 6, 3, equal_style, self.calculate_result),
            ('!', 6, 4, sci_style, lambda: self.add_to_display('!')),
        ]
        
        for text, row, col, style, cmd in buttons:
            btn = ctk.CTkButton(self, text=text, command=cmd, height=50, corner_radius=8, **style)
            btn.grid(row=row, column=col, padx=4, pady=4, sticky="nsew")

    def add_to_display(self, val):
        current = self.display_var.get()
        if current == "Error":
            self.display_var.set(val)
        else:
            self.display_var.set(current + val)
            
    def clear_display(self):
        self.display_var.set("")
        
    def backspace(self):
        current = self.display_var.get()
        if current and current != "Error":
            self.display_var.set(current[:-1])
            
    def calculate_result(self):
        expr = self.display_var.get()
        if not expr:
            return
        
        try:
            import sympy
            from sympy.parsing.sympy_parser import parse_expr, standard_transformations, implicit_multiplication_application, factorial_notation
            
            # Reemplazar símbolos para que SymPy los lea correctamente y quitar comas
            expr_cleaned = expr.replace(',', '').replace('^', '**')
            transformations = standard_transformations + (implicit_multiplication_application, factorial_notation)
            parsed = parse_expr(expr_cleaned, transformations=transformations)
            result = parsed.evalf()
            
            if result.is_real:
                if result.has(sympy.oo, -sympy.oo, sympy.zoo, sympy.nan):
                    self.display_var.set("Error")
                    return
                
                if result.is_integer or int(result) == result:
                    res_str = f"{int(result):,}"
                else:
                    val = float(result)
                    res_str = f"{round(val, 10):,}"

            else:
                self.display_var.set("Error")
                return
                
            self.display_var.set(res_str)
        except Exception:
            self.display_var.set("Error")


