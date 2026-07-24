import sympy as sp
import numpy as np
from sympy.parsing.sympy_parser import parse_expr, standard_transformations, implicit_multiplication_application, convert_xor

# =====================================================================
# 1. LÓGICA MATEMÁTICA (MathSolver)
# =====================================================================
class MathSolver:
    @staticmethod
    def parse_expression(expr_str):
        """Parsea una expresión de texto a una expresión simbólica de SymPy de manera robusta."""
        x, y = sp.symbols('x y', real=True)
        local_dict = {'x': x, 'y': y}
        transformations = standard_transformations + (implicit_multiplication_application, convert_xor)
        expr_str = expr_str.replace('·', '*').replace('×', '*').strip()
        if not expr_str:
            raise ValueError("La expresión matemática no puede estar vacía.")
        return parse_expr(expr_str, local_dict=local_dict, transformations=transformations)

    @staticmethod
    def solve_graphic(f_str, constraints_list, x_range, y_range, goal):
        """
        Calcula y evalúa los elementos necesarios para el Método Gráfico No Lineal.
        """
        x, y = sp.symbols('x y', real=True)
        f_sym = MathSolver.parse_expression(f_str)
        
        parsed_constraints = []
        for c_str in constraints_list:
            c_str = c_str.strip()
            if not c_str:
                continue
            c_sym = MathSolver.parse_expression(c_str)
            # Si no es de tipo relacional (ej: x >= 0), asumimos >= 0 por defecto
            if not isinstance(c_sym, sp.core.relational.Relational):
                c_sym = c_sym >= 0
            parsed_constraints.append(c_sym)
            
        x_min, x_max = x_range
        y_min, y_max = y_range
        
        # Malla numérica
        x_vals = np.linspace(x_min, x_max, 300)
        y_vals = np.linspace(y_min, y_max, 300)
        X, Y = np.meshgrid(x_vals, y_vals)
        
        feasible_mask = np.ones(X.shape, dtype=bool)
        
        # Evaluar restricciones sobre la malla
        for c_sym in parsed_constraints:
            try:
                c_func = sp.lambdify((x, y), c_sym, modules=['numpy'])
                res = c_func(X, Y)
                if isinstance(res, (bool, np.bool_)):
                    res = np.full(X.shape, res, dtype=bool)
                feasible_mask &= res.astype(bool)
            except Exception:
                # Fallback: evaluar punto por punto con sympy.subs
                res = np.zeros(X.shape, dtype=bool)
                for r_idx in range(X.shape[0]):
                    for c_idx in range(X.shape[1]):
                        res[r_idx, c_idx] = bool(c_sym.subs({x: X[r_idx, c_idx], y: Y[r_idx, c_idx]}))
                feasible_mask &= res
            
        # Evaluar función objetivo
        f_func = sp.lambdify((x, y), f_sym, modules=['numpy'])
        Z = f_func(X, Y)
        if np.isscalar(Z):
            Z = np.full(X.shape, Z)
            
        Z_feasible = np.where(feasible_mask, Z, np.nan)
        
        opt_point = None
        if np.any(feasible_mask):
            if goal == "Maximizar":
                idx = np.nanargmax(Z_feasible)
            else:
                idx = np.nanargmin(Z_feasible)
            opt_x = float(X.flatten()[idx])
            opt_y = float(Y.flatten()[idx])
            opt_val = float(Z_feasible.flatten()[idx])
            opt_point = (opt_x, opt_y, opt_val)
            
        return f_sym, parsed_constraints, X, Y, Z, feasible_mask, opt_point


    @staticmethod
    def _solve_1d_steps(eq, var):
        steps = []
        try:
            factored = sp.factor(eq)
            if factored != eq:
                steps.append(f"   a) Factorizamos la expresión:")
                steps.append(f"      {factored} = 0")
        except Exception:
            pass
        sols = sp.solve(eq, var)
        steps.append(f"   b) Despejamos '{var}':")
        steps.append(f"      {var} = {sols}")
        return steps, sols

    @staticmethod
    def _system_solver_steps(eq1, eq2, x, y, eq1_name="fx", eq2_name="fy"):
        steps = []
        sols = []
        
        # 1) Intento despejar x de eq1
        try:
            x_sols_eq1 = sp.solve(eq1, x)
            if len(x_sols_eq1) == 1:
                x_sub = x_sols_eq1[0]
                steps.append(f"   a) Método de Sustitución: Despejamos '{x}' de {eq1_name} = 0:")
                steps.append(f"      {x} = {x_sub}")
                eq2_sub = sp.simplify(eq2.subs(x, x_sub))
                steps.append(f"   b) Sustituimos '{x}' en {eq2_name} = 0:")
                steps.append(f"      {eq2_sub} = 0")
                y_sols = sp.solve(eq2_sub, y)
                steps.append(f"   c) Resolvemos la ecuación resultante para '{y}':")
                steps.append(f"      {y} = {y_sols}")
                steps.append(f"   d) Sustituimos cada valor de '{y}' en la expresión de '{x}':")
                for y_val in y_sols:
                    x_val = sp.simplify(x_sub.subs(y, y_val))
                    sols.append({x: x_val, y: y_val})
                    steps.append(f"      Para y = {y_val}  --->  x = {x_val}")
                return steps, sols
        except Exception:
            pass
            
        # 2) Intento despejar y de eq1
        try:
            y_sols_eq1 = sp.solve(eq1, y)
            if len(y_sols_eq1) == 1:
                y_sub = y_sols_eq1[0]
                steps.append(f"   a) Método de Sustitución: Despejamos '{y}' de {eq1_name} = 0:")
                steps.append(f"      {y} = {y_sub}")
                eq2_sub = sp.simplify(eq2.subs(y, y_sub))
                steps.append(f"   b) Sustituimos '{y}' en {eq2_name} = 0:")
                steps.append(f"      {eq2_sub} = 0")
                x_sols = sp.solve(eq2_sub, x)
                steps.append(f"   c) Resolvemos la ecuación resultante para '{x}':")
                steps.append(f"      {x} = {x_sols}")
                steps.append(f"   d) Sustituimos cada valor de '{x}' en la expresión de '{y}':")
                for x_val in x_sols:
                    y_val = sp.simplify(y_sub.subs(x, x_val))
                    sols.append({x: x_val, y: y_val})
                    steps.append(f"      Para x = {x_val}  --->  y = {y_val}")
                return steps, sols
        except Exception:
            pass
            
        # Fallback
        steps.append("   a) El sistema es complejo. Aplicamos resolución simultánea algebraica:")
        sols = sp.solve([eq1, eq2], (x, y), dict=True)
        for sol in sols:
            steps.append(f"      Punto: x = {sol.get(x)}, y = {sol.get(y)}")
        return steps, sols

    @staticmethod
    def solve_substitution(f_str, eq_str):
        """
        Lógica del Método de Sustitución para optimización con restricciones de igualdad.
        """
        x, y = sp.symbols('x y', real=True)
        f_sym = MathSolver.parse_expression(f_str)
        
        if '=' in eq_str:
            lhs_str, rhs_str = eq_str.split('=', 1)
            eq_expr = MathSolver.parse_expression(lhs_str) - MathSolver.parse_expression(rhs_str)
        else:
            eq_expr = MathSolver.parse_expression(eq_str)
            
        steps = []
        steps.append(f"Función Objetivo: f(x, y) = {f_sym}")
        steps.append(f"Restricción de Igualdad: {eq_expr} = 0")
        
        # Despejar una variable (preferencia a 'y')
        y_sols = sp.solve(eq_expr, y)
        solved_var = None
        independent_var = None
        subs_expr = None
        
        if y_sols:
            solved_var = y
            independent_var = x
            subs_expr = y_sols[0]
            steps.append(f"\n1. Despejamos la variable 'y' de la restricción:\n   y = {subs_expr}")
        else:
            x_sols = sp.solve(eq_expr, x)
            if x_sols:
                solved_var = x
                independent_var = y
                subs_expr = x_sols[0]
                steps.append(f"\n1. Despejamos la variable 'x' de la restricción:\n   x = {subs_expr}")
            else:
                raise ValueError("No se pudo despejar ninguna variable de la restricción de igualdad dada.")
                
        # Sustitución
        f_sub = f_sym.subs(solved_var, subs_expr)
        # Simplificar
        f_sub = sp.simplify(f_sub)
        steps.append(f"\n2. Sustituimos en la función objetivo para obtener una función de una sola variable:\n   f({independent_var}) = {f_sub}")
        
        # Primera derivada
        df_sub = sp.diff(f_sub, independent_var)
        steps.append(f"\n3. Calculamos la primera derivada respecto a '{independent_var}':\n   f'({independent_var}) = {df_sub}")
        
        # Puntos críticos
        steps.append(f"\n4. Igualamos la derivada a cero para encontrar puntos críticos:\n   {df_sub} = 0")
        sub_steps, crit_points = MathSolver._solve_1d_steps(df_sub, independent_var)
        steps.extend(sub_steps)
        
        # Segunda derivada para clasificación
        d2f_sub = sp.diff(df_sub, independent_var)
        steps.append(f"\n5. Calculamos la segunda derivada para evaluar concavidad/convexidad:\n   f''({independent_var}) = {d2f_sub}")
        
        results = []
        real_pts_count = 0
        
        for cp in crit_points:
            if not cp.is_real:
                continue
            real_pts_count += 1
            
            # Evaluar la otra coordenada
            other_val = subs_expr.subs(independent_var, cp)
            if solved_var == y:
                pt_x = cp
                pt_y = other_val
            else:
                pt_x = other_val
                pt_y = cp
                
            # Evaluar función original y segunda derivada
            f_val = f_sym.subs({x: pt_x, y: pt_y})
            d2_val = d2f_sub.subs(independent_var, cp)
            
            if d2_val > 0:
                classification = "Mínimo Local"
            elif d2_val < 0:
                classification = "Máximo Local"
            else:
                classification = "Punto de Inflexión / Inconclusivo (f'' = 0)"
                
            results.append({
                'pt': (pt_x, pt_y),
                'val': f_val,
                'd2_val': d2_val,
                'class': classification
            })
            
            steps.append(f"\n   -> Evaluación de punto crítico {independent_var} = {cp}:")
            steps.append(f"      - Punto óptimo completo (x, y) = ({pt_x}, {pt_y})")
            steps.append(f"      - Valor en la función objetivo: f({pt_x}, {pt_y}) = {f_val}")
            steps.append(f"      - Segunda derivada evaluada: f''({cp}) = {d2_val}")
            steps.append(f"      - Clasificación del punto: {classification}")
            
        if real_pts_count == 0:
            steps.append("\n   [!] No se encontraron puntos críticos reales.")
            
        return steps, results

    @staticmethod
    def solve_hessian(f_str):
        """
        Lógica del Criterio del Determinante Hessiano para optimización multivariable libre.
        """
        x, y = sp.symbols('x y', real=True)
        f_sym = MathSolver.parse_expression(f_str)
        
        # Gradiente
        fx = sp.diff(f_sym, x)
        fy = sp.diff(f_sym, y)
        
        steps = []
        steps.append(f"Función Objetivo: f(x, y) = {f_sym}")
        steps.append(f"\n1. Calculamos las derivadas parciales de primer orden (Gradiente):")
        steps.append(f"   fx = df/dx = {fx}")
        steps.append(f"   fy = df/dy = {fy}")
        
        # Puntos críticos
        steps.append(f"\n2. Igualamos a cero el Gradiente y resolvemos el sistema:")
        steps.append(f"   fx: {fx} = 0")
        steps.append(f"   fy: {fy} = 0")
        sys_steps, sols = MathSolver._system_solver_steps(fx, fy, x, y, "fx", "fy")
        steps.extend(sys_steps)
        
        # Derivadas de segundo orden
        fxx = sp.diff(fx, x)
        fyy = sp.diff(fy, y)
        fxy = sp.diff(fx, y)
        
        H = sp.Matrix([[fxx, fxy], [fxy, fyy]])
        steps.append(f"\n3. Calculamos las derivadas parciales de segundo orden:")
        steps.append(f"   fxx = d^2f/dx^2 = {fxx}")
        steps.append(f"   fyy = d^2f/dy^2 = {fyy}")
        steps.append(f"   fxy = d^2f/dxdy = {fxy}")
        steps.append(f"\n4. Matriz Hessiana simbólica H(x, y):")
        steps.append(f"   {H}")
        
        results = []
        real_pts_count = 0
        
        for i, sol in enumerate(sols):
            xc = sol.get(x)
            yc = sol.get(y)
            
            if xc is None or yc is None or not xc.is_real or not yc.is_real:
                continue
            real_pts_count += 1
            
            # Evaluar términos de la matriz Hessiana
            fxx_val = fxx.subs({x: xc, y: yc})
            fyy_val = fyy.subs({x: xc, y: yc})
            fxy_val = fxy.subs({x: xc, y: yc})
            
            H_eval = H.subs({x: xc, y: yc})
            D = H_eval.det()
            fval = f_sym.subs({x: xc, y: yc})
            
            # Clasificación usando el criterio
            if D > 0:
                if fxx_val > 0:
                    classification = "Mínimo Local"
                elif fxx_val < 0:
                    classification = "Máximo Local"
                else:
                    classification = "Inconclusivo (fxx = 0)"
            elif D < 0:
                classification = "Punto de Silla"
            else:
                classification = "Criterio Inconclusivo (Determinante = 0)"
                
            results.append({
                'pt': (xc, yc),
                'fxx': fxx_val,
                'fyy': fyy_val,
                'fxy': fxy_val,
                'det': D,
                'class': classification,
                'val': fval
            })
            
            steps.append(f"\n   -> Evaluación de Punto Crítico {real_pts_count}: P({xc}, {yc})")
            steps.append(f"      - Matriz Hessiana evaluada:")
            steps.append(f"        | {fxx_val}  {fxy_val} |")
            steps.append(f"        | {fxy_val}  {fyy_val} |")
            steps.append(f"      - Determinante D = {D}")
            steps.append(f"      - fxx = {fxx_val}")
            steps.append(f"      - Valor en la función f({xc}, {yc}) = {fval}")
            steps.append(f"      - Conclusión: {classification}")
            
        if real_pts_count == 0:
            steps.append("\n   [!] No se encontraron puntos críticos reales.")
            
        return steps, results, H


