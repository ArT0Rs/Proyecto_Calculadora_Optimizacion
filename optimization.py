import tkinter as tk
from tkinter import messagebox
import customtkinter as ctk
import sympy as sp
import numpy as np
import matplotlib
matplotlib.use('TkAgg')
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from matplotlib.figure import Figure
from math_solver import MathSolver

import tkinter as tk

# =====================================================================
# TECLADO VIRTUAL DE OPTIMIZACIÓN
# =====================================================================
class OptimizationKeypad(ctk.CTkFrame):
    def __init__(self, master, parent_window, **kwargs):
        super().__init__(master, **kwargs)
        self.parent_window = parent_window
        self.parent_window.active_input = None
        
        self.grid_columnconfigure((0, 1, 2, 3, 4), weight=1, uniform="k_cols")
        self.grid_rowconfigure((0, 1, 2, 3, 4, 5), weight=1, uniform="k_rows")
        
        # Estilos
        num_style = {"fg_color": "#2c3e50", "hover_color": "#34495e", "text_color": "#ffffff", "font": ("Segoe UI", 14, "bold")}
        op_style = {"fg_color": "#2980b9", "hover_color": "#3498db", "text_color": "#ffffff", "font": ("Segoe UI", 14, "bold")}
        clear_style = {"fg_color": "#c0392b", "hover_color": "#e74c3c", "text_color": "#ffffff", "font": ("Segoe UI", 14, "bold")}
        sci_style = {"fg_color": "#8e44ad", "hover_color": "#9b59b6", "text_color": "#ffffff", "font": ("Segoe UI", 13, "bold")}
        var_style = {"fg_color": "#d35400", "hover_color": "#e67e22", "text_color": "#ffffff", "font": ("Segoe UI", 14, "bold")}
        
        buttons = [
            ('sin', 0, 0, sci_style, lambda: self.add_text('sin(')),
            ('cos', 0, 1, sci_style, lambda: self.add_text('cos(')),
            ('tan', 0, 2, sci_style, lambda: self.add_text('tan(')),
            ('C', 0, 3, clear_style, self.clear_active),
            ('⌫', 0, 4, clear_style, self.backspace_active),
            
            ('√', 1, 0, sci_style, lambda: self.add_text('sqrt(')),
            ('(', 1, 1, op_style, lambda: self.add_text('(')),
            (')', 1, 2, op_style, lambda: self.add_text(')')),
            ('x²', 1, 3, sci_style, lambda: self.add_text('^2')),
            ('x^y', 1, 4, sci_style, lambda: self.add_text('^')),
            
            ('x', 2, 0, var_style, lambda: self.add_text('x')),
            ('7', 2, 1, num_style, lambda: self.add_text('7')),
            ('8', 2, 2, num_style, lambda: self.add_text('8')),
            ('9', 2, 3, num_style, lambda: self.add_text('9')),
            ('/', 2, 4, op_style, lambda: self.add_text('/')),
            
            ('y', 3, 0, var_style, lambda: self.add_text('y')),
            ('4', 3, 1, num_style, lambda: self.add_text('4')),
            ('5', 3, 2, num_style, lambda: self.add_text('5')),
            ('6', 3, 3, num_style, lambda: self.add_text('6')),
            ('×', 3, 4, op_style, lambda: self.add_text('*')),
            
            ('<=', 4, 0, op_style, lambda: self.add_text('<=')),
            ('1', 4, 1, num_style, lambda: self.add_text('1')),
            ('2', 4, 2, num_style, lambda: self.add_text('2')),
            ('3', 4, 3, num_style, lambda: self.add_text('3')),
            ('-', 4, 4, op_style, lambda: self.add_text('-')),
            
            ('>=', 5, 0, op_style, lambda: self.add_text('>=')),
            ('0', 5, 1, num_style, lambda: self.add_text('0')),
            ('.', 5, 2, num_style, lambda: self.add_text('.')),
            ('=', 5, 3, op_style, lambda: self.add_text('=')),
            ('+', 5, 4, op_style, lambda: self.add_text('+')),
        ]
        
        for text, row, col, style, cmd in buttons:
            btn = ctk.CTkButton(self, text=text, command=cmd, height=35, corner_radius=6, **style)
            btn.grid(row=row, column=col, padx=2, pady=2, sticky="nsew")
            
    def bind_focus(self):
        def _bind(widget):
            for child in widget.winfo_children():
                if isinstance(child, (ctk.CTkEntry, ctk.CTkTextbox)):
                    child.bind("<FocusIn>", self._on_focus, add="+")
                _bind(child)
        _bind(self.parent_window)
        
    def _on_focus(self, event):
        self.parent_window.active_input = event.widget
        
    def add_text(self, text):
        active = self.parent_window.active_input
        if active:
            try:
                active.insert("insert", text)
            except Exception:
                pass
            
    def clear_active(self):
        active = self.parent_window.active_input
        if active:
            try:
                if isinstance(active, ctk.CTkTextbox):
                    active.delete("1.0", "end")
                else:
                    active.delete(0, "end")
            except Exception:
                pass
                
    def backspace_active(self):
        active = self.parent_window.active_input
        if active:
            try:
                if isinstance(active, ctk.CTkTextbox):
                    active.delete("insert-1c", "insert")
                else:
                    idx = active.index("insert")
                    if idx > 0:
                        active.delete(idx-1, idx)
            except Exception:
                pass

# 3. SUB-VENTANA: MÉTODO GRÁFICO (NO LINEAL)
# =====================================================================
class GraphicMethodWindow(ctk.CTkToplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("Método Gráfico (No Lineal) - Suite de Optimización")
        self.geometry("1100x750")
        
        self.lift()
        self.focus_force()
        # self.grab_set()
        
        # Grid layout de 2 columnas principales
        self.grid_columnconfigure(0, weight=3) # Entradas y Texto
        self.grid_columnconfigure(1, weight=5) # Matplotlib Canvas
        self.grid_rowconfigure(0, weight=1)
        
        # Panel Izquierdo
        left_panel = ctk.CTkScrollableFrame(self, fg_color="transparent")
        left_panel.grid(row=0, column=0, padx=15, pady=15, sticky="nsew")
        
        title_lbl = ctk.CTkLabel(left_panel, text="Método Gráfico No Lineal", font=("Segoe UI", 20, "bold"), text_color="#3498db")
        title_lbl.pack(anchor="w", pady=(0, 10))
        
        # Campo Función Objetivo
        f_lbl = ctk.CTkLabel(left_panel, text="Función Objetivo f(x, y):", font=("Segoe UI", 13, "bold"))
        f_lbl.pack(anchor="w", pady=(5, 2))
        self.f_entry = ctk.CTkEntry(left_panel, font=("Consolas", 14), height=35)
        self.f_entry.insert(0, "x*y")
        self.f_entry.pack(fill="x", pady=2)
        
        # Campo Restricciones
        c_lbl = ctk.CTkLabel(left_panel, text="Restricciones (Inecuaciones, una por línea):", font=("Segoe UI", 13, "bold"))
        c_lbl.pack(anchor="w", pady=(10, 2))
        self.c_textbox = ctk.CTkTextbox(left_panel, font=("Consolas", 13), height=100, border_width=1, border_color="#34495e")
        self.c_textbox.insert("1.0", "x^2 + y^2 <= 4\nx >= 0\ny >= 0")
        self.c_textbox.pack(fill="x", pady=2)
        
        # Rango de variables
        range_lbl = ctk.CTkLabel(left_panel, text="Límites de Gráfico y Búsqueda:", font=("Segoe UI", 13, "bold"))
        range_lbl.pack(anchor="w", pady=(10, 2))
        
        range_frame = ctk.CTkFrame(left_panel, fg_color="transparent")
        range_frame.pack(fill="x", pady=2)
        range_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)
        
        ctk.CTkLabel(range_frame, text="X min:", font=("Segoe UI", 11)).grid(row=0, column=0, sticky="w")
        self.xmin_entry = ctk.CTkEntry(range_frame, font=("Consolas", 12), width=50)
        self.xmin_entry.insert(0, "-1")
        self.xmin_entry.grid(row=0, column=1, sticky="ew", padx=2)
        
        ctk.CTkLabel(range_frame, text="X max:", font=("Segoe UI", 11)).grid(row=0, column=2, sticky="w", padx=(5, 0))
        self.xmax_entry = ctk.CTkEntry(range_frame, font=("Consolas", 12), width=50)
        self.xmax_entry.insert(0, "3")
        self.xmax_entry.grid(row=0, column=3, sticky="ew", padx=2)
        
        range_frame_y = ctk.CTkFrame(left_panel, fg_color="transparent")
        range_frame_y.pack(fill="x", pady=2)
        range_frame_y.grid_columnconfigure((0, 1, 2, 3), weight=1)
        
        ctk.CTkLabel(range_frame_y, text="Y min:", font=("Segoe UI", 11)).grid(row=0, column=0, sticky="w")
        self.ymin_entry = ctk.CTkEntry(range_frame_y, font=("Consolas", 12), width=50)
        self.ymin_entry.insert(0, "-1")
        self.ymin_entry.grid(row=0, column=1, sticky="ew", padx=2)
        
        ctk.CTkLabel(range_frame_y, text="Y max:", font=("Segoe UI", 11)).grid(row=0, column=2, sticky="w", padx=(5, 0))
        self.ymax_entry = ctk.CTkEntry(range_frame_y, font=("Consolas", 12), width=50)
        self.ymax_entry.insert(0, "3")
        self.ymax_entry.grid(row=0, column=3, sticky="ew", padx=2)
        
        # Objetivo de Optimización
        opt_lbl = ctk.CTkLabel(left_panel, text="Meta de Optimización:", font=("Segoe UI", 13, "bold"))
        opt_lbl.pack(anchor="w", pady=(10, 2))
        self.goal_selector = ctk.CTkSegmentedButton(left_panel, values=["Maximizar", "Minimizar"])
        self.goal_selector.set("Maximizar")
        self.goal_selector.pack(fill="x", pady=2)
        
        # Botón Calcular
        calc_btn = ctk.CTkButton(left_panel, text="Calcular y Graficar", font=("Segoe UI", 14, "bold"), fg_color="#27ae60", hover_color="#2ecc71", command=self.calculate)
        calc_btn.pack(fill="x", pady=15)
        
        # Teclado Virtual
        self.keypad = OptimizationKeypad(left_panel, self, fg_color="transparent")
        self.keypad.pack(fill="x", pady=(0, 15))
        
        # Cuadro de resultados de texto
        res_lbl = ctk.CTkLabel(left_panel, text="Resultados del Análisis:", font=("Segoe UI", 13, "bold"))
        res_lbl.pack(anchor="w", pady=(5, 2))
        self.res_text = ctk.CTkTextbox(left_panel, font=("Consolas", 12), height=150, state="disabled")
        self.res_text.pack(fill="both", expand=True, pady=2)
        
        # Panel Derecho (Gráfico)
        self.right_panel = ctk.CTkFrame(self, fg_color="#1e1e1e", corner_radius=12)
        self.right_panel.grid(row=0, column=1, padx=15, pady=15, sticky="nsew")
        
        # Instanciar el plot vacío
        self.fig = Figure(figsize=(6, 5), dpi=100)
        self.ax = self.fig.add_subplot(111)
        self._style_axes()
        
        self.canvas = FigureCanvasTkAgg(self.fig, master=self.right_panel)
        self.canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)
        
        self.toolbar = NavigationToolbar2Tk(self.canvas, self.right_panel)
        self.toolbar.configure(background="#1e1e1e")
        self.toolbar.update()
        
        self.keypad.bind_focus()
        
    def _style_axes(self):
        """Aplica colores oscuros al canvas para mantener una estética premium."""
        self.fig.patch.set_facecolor('#1e1e1e')
        self.ax.set_facecolor('#121212')
        self.ax.spines['bottom'].set_color('#888888')
        self.ax.spines['top'].set_color('#888888')
        self.ax.spines['left'].set_color('#888888')
        self.ax.spines['right'].set_color('#888888')
        self.ax.xaxis.label.set_color('#ffffff')
        self.ax.yaxis.label.set_color('#ffffff')
        self.ax.tick_params(colors='#ffffff', which='both')
        self.ax.title.set_color('#ffffff')
        self.ax.grid(True, color='#2c3e50', linestyle='--', alpha=0.5)

    def calculate(self):
        try:
            f_str = self.f_entry.get()
            raw_constraints = self.c_textbox.get("1.0", "end-1c").split('\n')
            constraints = [c for c in raw_constraints if c.strip()]
            
            x_min = float(self.xmin_entry.get())
            x_max = float(self.xmax_entry.get())
            y_min = float(self.ymin_entry.get())
            y_max = float(self.ymax_entry.get())
            
            goal = self.goal_selector.get()
            
            # Ejecutar lógica del solver
            f_sym, parsed_constraints, X, Y, Z, mask, opt_point = MathSolver.solve_graphic(
                f_str, constraints, (x_min, x_max), (y_min, y_max), goal
            )
            
            # Limpiar y redibujar gráfica
            self.fig.clf()
            self.ax = self.fig.add_subplot(111)
            self._style_axes()
            
            # Dibujar curvas de nivel
            contour_levels = 25
            cp = self.ax.contour(X, Y, Z, levels=contour_levels, cmap='viridis', alpha=0.6)
            cbar = self.fig.colorbar(cp, ax=self.ax, shrink=0.8)
            cbar.ax.tick_params(colors='white')
            cbar.set_label("Valor f(x, y)", color='white')
            
            # Sombrear la región factible
            # Usamos contourf sobre la máscara
            self.ax.contourf(X, Y, mask.astype(float), levels=[0.5, 1.5], colors=['#2ecc71'], alpha=0.35)
            
            # Dibujar los límites de cada restricción
            x_sym, y_sym = sp.symbols('x y', real=True)
            for c_sym in parsed_constraints:
                try:
                    boundary_expr = c_sym.lhs - c_sym.rhs
                    boundary_func = sp.lambdify((x_sym, y_sym), boundary_expr, modules=['numpy'])
                    Z_boundary = boundary_func(X, Y)
                    if np.isscalar(Z_boundary):
                        Z_boundary = np.full(X.shape, Z_boundary)
                except Exception:
                    # Fallback: evaluar punto por punto
                    boundary_expr = c_sym.lhs - c_sym.rhs
                    Z_boundary = np.zeros(X.shape)
                    for r_idx in range(X.shape[0]):
                        for c_idx in range(X.shape[1]):
                            Z_boundary[r_idx, c_idx] = float(boundary_expr.subs({x_sym: X[r_idx, c_idx], y_sym: Y[r_idx, c_idx]}))
                
                self.ax.contour(X, Y, Z_boundary, levels=[0], colors='#e74c3c', linestyles='dashed', linewidths=1.8)
            
            result_str = f"Función Objetivo:\n  f(x, y) = {f_sym}\n\nRestricciones:\n"
            for c_sym in parsed_constraints:
                result_str += f"  - {c_sym}\n"
                
            if opt_point:
                opt_x, opt_y, opt_val = opt_point
                # Graficar estrella en el punto óptimo
                self.ax.plot(opt_x, opt_y, '*', markersize=14, color='#f1c40f', markeredgecolor='black', markeredgewidth=1.2, label='Punto Óptimo')
                self.ax.legend(facecolor='#1e1e1e', labelcolor='white')
                
                # Anotación en la gráfica
                self.ax.annotate(f"Óptimo ({opt_x:.3f}, {opt_y:.3f})",
                                    xy=(opt_x, opt_y),
                                    xytext=(15, 15),
                                    textcoords='offset points',
                                    bbox=dict(boxstyle="round,pad=0.3", fc="#2c3e50", ec="none", alpha=0.85),
                                    color="white",
                                    fontsize=9,
                                    arrowprops=dict(arrowstyle="->", color="white", connectionstyle="arc3,rad=0.1"))
                
                result_str += f"\nResultado de la Optimización ({goal}):\n"
                result_str += f"  - x_opt = {opt_x:.5f}\n"
                result_str += f"  - y_opt = {opt_y:.5f}\n"
                result_str += f"  - Valor Óptimo f(x_opt, y_opt) = {opt_val:.5f}\n"
            else:
                result_str += f"\n[!] Región Factible Vacía o no se encontró solución óptima en el rango analizado."
                
            self.ax.set_title(f"Método Gráfico ({goal})", fontsize=14, fontweight="bold", pad=10)
            self.ax.set_xlabel("Eje X")
            self.ax.set_ylabel("Eje Y")
            self.ax.set_xlim(x_min, x_max)
            self.ax.set_ylim(y_min, y_max)
            
            self.canvas.draw()
            
            # Formatear la salida para que sea matemáticamente correcta
            result_str = result_str.replace('**', '^').replace('*', '·')
            
            # Escribir resultados de texto
            self.res_text.configure(state="normal")
            self.res_text.delete("1.0", "end")
            self.res_text.insert("1.0", result_str)
            self.res_text.configure(state="disabled")
            
        except Exception as e:
            messagebox.showerror("Error de Cálculo", f"Ocurrió un error al procesar las funciones:\n{str(e)}")


# =====================================================================
# 4. SUB-VENTANA: MÉTODO DE SUSTITUCIÓN
# =====================================================================
class SubstitutionMethodWindow(ctk.CTkToplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("Método de Sustitución - Suite de Optimización")
        self.geometry("950x650")
        
        self.lift()
        self.focus_force()
        # self.grab_set()
        
        self.grid_columnconfigure(0, weight=2)
        self.grid_columnconfigure(1, weight=3)
        self.grid_rowconfigure(0, weight=1)
        
        # Panel Izquierdo (Entradas)
        left_panel = ctk.CTkFrame(self, fg_color="transparent")
        left_panel.grid(row=0, column=0, padx=15, pady=15, sticky="nsew")
        
        title_lbl = ctk.CTkLabel(left_panel, text="Método de Sustitución", font=("Segoe UI", 20, "bold"), text_color="#3498db")
        title_lbl.pack(anchor="w", pady=(0, 10))
        
        # Campo Función Objetivo
        f_lbl = ctk.CTkLabel(left_panel, text="Función Objetivo f(x, y):", font=("Segoe UI", 13, "bold"))
        f_lbl.pack(anchor="w", pady=(5, 2))
        self.f_entry = ctk.CTkEntry(left_panel, font=("Consolas", 14), height=35)
        self.f_entry.insert(0, "x^2 + y^2")
        self.f_entry.pack(fill="x", pady=2)
        
        # Campo Restricción de Igualdad
        eq_lbl = ctk.CTkLabel(left_panel, text="Restricción de Igualdad g(x, y) = c:", font=("Segoe UI", 13, "bold"))
        eq_lbl.pack(anchor="w", pady=(10, 2))
        self.eq_entry = ctk.CTkEntry(left_panel, font=("Consolas", 14), height=35)
        self.eq_entry.insert(0, "x + y = 2")
        self.eq_entry.pack(fill="x", pady=2)
        
        # Botón Resolver
        calc_btn = ctk.CTkButton(left_panel, text="Resolver Paso a Paso", font=("Segoe UI", 14, "bold"), fg_color="#27ae60", hover_color="#2ecc71", command=self.calculate)
        calc_btn.pack(fill="x", pady=20)
        
        # Teclado Virtual
        self.keypad = OptimizationKeypad(left_panel, self, fg_color="transparent")
        self.keypad.pack(fill="x", pady=(0, 15))
        
        info_lbl = ctk.CTkLabel(left_panel, text="Nota: El método despejará analíticamente una de las variables (usualmente 'y'), realizará la sustitución algebraica directa y calculará los puntos críticos de la función univariable resultante.", justify="left", font=("Segoe UI", 11), text_color="#aaaaaa", wraplength=320)
        info_lbl.pack(anchor="w", pady=10)
        
        # Panel Derecho (Resultados de texto detallados)
        right_panel = ctk.CTkFrame(self, fg_color="#1e1e1e", corner_radius=12)
        right_panel.grid(row=0, column=1, padx=15, pady=15, sticky="nsew")
        
        res_lbl = ctk.CTkLabel(right_panel, text="Resolución Analítica y Clasificación", font=("Segoe UI", 15, "bold"), text_color="#2ecc71")
        res_lbl.pack(anchor="w", padx=15, pady=(15, 5))
        
        self.res_textbox = ctk.CTkTextbox(right_panel, font=("Consolas", 13), border_width=0)
        self.res_textbox.pack(fill="both", expand=True, padx=15, pady=(5, 15))
        
        self.keypad.bind_focus()
        
    def calculate(self):
        try:
            f_str = self.f_entry.get()
            eq_str = self.eq_entry.get()
            
            # Ejecutar lógica del solver
            steps, results = MathSolver.solve_substitution(f_str, eq_str)
            
            output = ""
            for step in steps:
                output += step + "\n"
                
            if results:
                output += "\n" + "="*50 + "\n"
                output += "RESUMEN DE PUNTOS CRÍTICOS ENCONTRADOS:\n"
                output += "="*50 + "\n"
                for idx, r in enumerate(results):
                    output += f"Punto {idx+1}: (x, y) = ({r['pt'][0]}, {r['pt'][1]})\n"
                    output += f"  - Valor óptimo f_opt = {r['val']}\n"
                    output += f"  - Tipo: {r['class']} (f'' = {r['d2_val']})\n\n"
            else:
                output += "\n[!] No se obtuvieron soluciones reales críticas."
                
            output = output.replace('**', '^').replace('*', '·')
            self.res_textbox.delete("1.0", "end")
            self.res_textbox.insert("1.0", output)
            
        except Exception as e:
            messagebox.showerror("Error de Cálculo", f"Ocurrió un error al procesar las funciones:\n{str(e)}")


# =====================================================================
# 5. SUB-VENTANA: DETERMINANTE HESSIANO
# =====================================================================
class HessianMethodWindow(ctk.CTkToplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("Criterio del Determinante Hessiano - Suite de Optimización")
        self.geometry("950x650")
        
        self.lift()
        self.focus_force()
        # self.grab_set()
        
        self.grid_columnconfigure(0, weight=2)
        self.grid_columnconfigure(1, weight=3)
        self.grid_rowconfigure(0, weight=1)
        
        # Panel Izquierdo (Entradas)
        left_panel = ctk.CTkFrame(self, fg_color="transparent")
        left_panel.grid(row=0, column=0, padx=15, pady=15, sticky="nsew")
        
        title_lbl = ctk.CTkLabel(left_panel, text="Determinante Hessiano", font=("Segoe UI", 20, "bold"), text_color="#3498db")
        title_lbl.pack(anchor="w", pady=(0, 10))
        
        # Campo Función Objetivo
        f_lbl = ctk.CTkLabel(left_panel, text="Función Objetivo f(x, y):", font=("Segoe UI", 13, "bold"))
        f_lbl.pack(anchor="w", pady=(5, 2))
        self.f_entry = ctk.CTkEntry(left_panel, font=("Consolas", 14), height=35)
        self.f_entry.insert(0, "x^3 + y^3 - 3·x - 12·y")
        self.f_entry.pack(fill="x", pady=2)
        
        # Botón Resolver
        calc_btn = ctk.CTkButton(left_panel, text="Calcular Matriz Hessiana", font=("Segoe UI", 14, "bold"), fg_color="#27ae60", hover_color="#2ecc71", command=self.calculate)
        calc_btn.pack(fill="x", pady=20)
        
        # Teclado Virtual
        self.keypad = OptimizationKeypad(left_panel, self, fg_color="transparent")
        self.keypad.pack(fill="x", pady=(0, 15))
        
        info_lbl = ctk.CTkLabel(left_panel, text="Nota: El Criterio de la Segunda Derivada Multivariable calcula los puntos donde el gradiente se anula (fx=0, fy=0). Luego evalúa la matriz de segundas derivadas (Matriz Hessiana) y clasifica cada punto mediante su determinante.", justify="left", font=("Segoe UI", 11), text_color="#aaaaaa", wraplength=320)
        info_lbl.pack(anchor="w", pady=10)
        
        # Panel Derecho (Resultados)
        right_panel = ctk.CTkFrame(self, fg_color="#1e1e1e", corner_radius=12)
        right_panel.grid(row=0, column=1, padx=15, pady=15, sticky="nsew")
        
        res_lbl = ctk.CTkLabel(right_panel, text="Resultado del Análisis Hessiano", font=("Segoe UI", 15, "bold"), text_color="#2ecc71")
        res_lbl.pack(anchor="w", padx=15, pady=(15, 5))
        
        self.res_textbox = ctk.CTkTextbox(right_panel, font=("Consolas", 13), border_width=0)
        self.res_textbox.pack(fill="both", expand=True, padx=15, pady=(5, 15))
        
        self.keypad.bind_focus()
        
    def calculate(self):
        try:
            f_str = self.f_entry.get()
            
            # Ejecutar lógica del solver
            steps, results, H_symbolic = MathSolver.solve_hessian(f_str)
            
            output = ""
            for step in steps:
                output += step + "\n"
                
            if results:
                output += "\n" + "="*50 + "\n"
                output += "TABLA RESUMEN DE CLASIFICACIÓN:\n"
                output += "="*50 + "\n"
                for idx, r in enumerate(results):
                    output += f"Punto crítico {idx+1}: ({r['pt'][0]}, {r['pt'][1]})\n"
                    output += f"  - Determinante Hessiano D = {r['det']}\n"
                    output += f"  - fxx = {r['fxx']}\n"
                    output += f"  - Valor f(x,y) = {r['val']}\n"
                    output += f"  - Clasificación: {r['class'].upper()}\n\n"
            else:
                output += "\n[!] No se encontraron puntos críticos reales estacionarios."
                
            output = output.replace('**', '^').replace('*', '·')
            self.res_textbox.delete("1.0", "end")
            self.res_textbox.insert("1.0", output)
            
        except Exception as e:
            messagebox.showerror("Error de Cálculo", f"Ocurrió un error al procesar las funciones:\n{str(e)}")


# =====================================================================
# 6. PANEL DERECHO DE OPTIMIZACIÓN EN LA VENTANA PRINCIPAL
# =====================================================================
class OptimizationPanel(ctk.CTkFrame):
    def __init__(self, master, app_instance, **kwargs):
        super().__init__(master, **kwargs)
        self.app = app_instance
        
        # Título del Panel de Optimización
        title_lbl = ctk.CTkLabel(
            self, 
            text="Herramientas de\nOptimización No Lineal", 
            font=("Segoe UI", 18, "bold"), 
            text_color="#3498db"
        )
        title_lbl.pack(pady=(20, 10))
        
        desc_lbl = ctk.CTkLabel(
            self, 
            text="Calculadora simbólica y gráfica para optimización avanzada de funciones multivariables.", 
            font=("Segoe UI", 11), 
            text_color="#aaaaaa", 
            wraplength=220, 
            justify="center"
        )
        desc_lbl.pack(pady=(0, 20))
        
        # Botones del Panel
        btn_config = [
            ("Método Gráfico (2D)", self.open_graphic_window, "#27ae60", "#2ecc71"),
            ("Método de Sustitución", self.open_substitution_window, "#8e44ad", "#9b59b6"),
            ("Determinante Hessiano", self.open_hessian_window, "#d35400", "#e67e22")
        ]
        
        for text, cmd, fg, hover in btn_config:
            btn = ctk.CTkButton(
                self, 
                text=text, 
                command=cmd, 
                font=("Segoe UI", 14, "bold"), 
                height=55, 
                corner_radius=10,
                fg_color=fg, 
                hover_color=hover,
                text_color="#ffffff"
            )
            btn.pack(fill="x", padx=20, pady=12)

    def open_graphic_window(self):
        # Evitar abrir múltiples ventanas del mismo tipo
        if not hasattr(self.app, 'graphic_win') or not self.app.graphic_win.winfo_exists():
            self.app.graphic_win = GraphicMethodWindow(self.app)
        else:
            self.app.graphic_win.focus()

    def open_substitution_window(self):
        if not hasattr(self.app, 'substitution_win') or not self.app.substitution_win.winfo_exists():
            self.app.substitution_win = SubstitutionMethodWindow(self.app)
        else:
            self.app.substitution_win.focus()

    def open_hessian_window(self):
        if not hasattr(self.app, 'hessian_win') or not self.app.hessian_win.winfo_exists():
            self.app.hessian_win = HessianMethodWindow(self.app)
        else:
            self.app.hessian_win.focus()