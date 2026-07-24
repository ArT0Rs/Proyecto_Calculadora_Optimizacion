
## 1. Módulo Principal (`main.py`)
Controla el arranque y la división de la pantalla.

```text
INICIO MÓDULO MAIN
    CONFIGURAR entorno visual (tema oscuro, colores por defecto).
    
    DEFINIR CLASE AplicacionPrincipal:
        MÉTODO INICIAR():
            ESTABLECER título "Calculadora y Suite de Optimización".
            CONFIGURAR tamaño de ventana a 980x600 sin redimensionar.
            
            DIVIDIR la ventana en dos columnas:
                - Columna Izquierda (60% del ancho).
                - Columna Derecha (40% del ancho).
                
            INSTANCIAR PanelCalculadora y asignarlo a la izquierda.
            INSTANCIAR PanelOptimizacion y asignarlo a la derecha.
            
            ESCUCHAR todas las teclas presionadas y enviarlas a 'procesar_teclado'.
            
        MÉTODO procesar_teclado(evento):
            SI la tecla presionada es "Borrar/BackSpace" ENTONCES
                INVOCAR PanelCalculadora.borrar_ultimo()
            SINO SI la tecla es "Escape" ENTONCES
                INVOCAR PanelCalculadora.limpiar_pantalla()
            SINO SI la tecla es un número u operador (0-9, +, -, *, /, .) ENTONCES
                INVOCAR PanelCalculadora.escribir(tecla)
            SINO SI la tecla es "Enter" o "=" ENTONCES
                INVOCAR PanelCalculadora.calcular()
            FIN SI
            
    CREAR objeto AplicacionPrincipal
    INICIAR bucle de interfaz gráfica
FIN MÓDULO MAIN
```

---

## 2. Módulo Calculadora (`calculator.py`)
Maneja la lógica de la calculadora básica tradicional.

```text
INICIO MÓDULO CALCULATOR
    DEFINIR CLASE PanelCalculadora:
        MÉTODO INICIAR():
            CREAR pantalla de texto vacía.
            CREAR matriz de botones numéricos (0-9) y de operaciones (+, -, *, /).
            ASIGNAR funciones a los botones (escribir, borrar, calcular).
            
        MÉTODO escribir(valor):
            SI el texto actual es "Error" ENTONCES
                REEMPLAZAR texto por 'valor'
            SINO
                AÑADIR 'valor' al final del texto actual
            FIN SI
            
        MÉTODO limpiar_pantalla():
            BORRAR todo el texto.
            
        MÉTODO borrar_ultimo():
            SI hay texto en pantalla y no es "Error" ENTONCES
                ELIMINAR el último carácter del texto.
                
        MÉTODO calcular():
            OBTENER expresión matemática de la pantalla.
            SI la pantalla está vacía ENTONCES
                SALIR del método.
                
            INTENTAR:
                REEMPLAZAR símbolos '^' por '**' para operaciones de potencia.
                ANALIZAR la expresión matemáticamente (usando SymPy).
                CALCULAR resultado exacto.
                
                SI el resultado es un número entero ENTONCES
                    MOSTRAR número sin decimales
                SINO
                    MOSTRAR número redondeado
                FIN SI
            EN CASO DE ERROR:
                MOSTRAR "Error" en pantalla
            FIN INTENTAR
FIN MÓDULO CALCULATOR
```

---

## 3. Interfaz de Optimización (`optimization.py`)
Maneja los formularios para ingresar datos y abrir las ventanas de resultados.

```text
INICIO MÓDULO OPTIMIZATION
    DEFINIR CLASE PanelOptimizacion:
        MÉTODO INICIAR():
            DIBUJAR título "Optimización Matemática".
            CREAR botones para los 3 métodos: 
                - Método Gráfico
                - Sustitución
                - Matriz Hessiana
                
        MÉTODO abrir_ventana_grafico():
            MOSTRAR ventana para pedir "Función Objetivo", "Restricciones" y "Rangos".
            AL CONFIRMAR:
                INVOCAR MotorMatematico.solve_graphic()
                DIBUJAR gráfico 2D usando Matplotlib y colores visuales.
                
        MÉTODO abrir_ventana_sustitucion():
            MOSTRAR ventana para pedir "Función Objetivo" y "Restricción de Igualdad".
            AL CONFIRMAR:
                INVOCAR MotorMatematico.solve_substitution()
                MOSTRAR los pasos matemáticos en una lista de texto en pantalla.
                
        MÉTODO abrir_ventana_hessiana():
            MOSTRAR ventana para pedir "Función Objetivo" (Multivariable).
            AL CONFIRMAR:
                INVOCAR MotorMatematico.solve_hessian()
                MOSTRAR matriz resultante, derivadas parciales y el determinante numérico.
FIN MÓDULO OPTIMIZATION
```

---

## 4. Motor de Cálculo Numérico (`math_solver.py`)
Contiene los algoritmos pesados para resolver el cálculo multivariable.

```text
INICIO MÓDULO MATH_SOLVER
    DEFINIR CLASE MotorMatematico:
    
        MÉTODO parsear_expresion(texto):
            LEER texto y transformarlo en una ecuación entendible por la máquina (SymPy).
            RETORNAR ecuación.
            
        MÉTODO solve_graphic(funcion, restricciones, rangos, objetivo):
            CONVERTIR función y restricciones a formato matemático.
            GENERAR una malla de miles de puntos de prueba (X, Y).
            INICIALIZAR máscara de "puntos factibles" como verdadera para todos.
            
            PARA CADA restricción EN restricciones:
                EVALUAR restricción en todos los puntos de la malla.
                DESCARTAR puntos que no cumplan la restricción (actualizar máscara).
                
            EVALUAR la función objetivo solo en puntos que quedaron válidos.
            SI objetivo es "Maximizar":
                ENCONTRAR punto numérico máximo.
            SINO:
                ENCONTRAR punto numérico mínimo.
            
            RETORNAR el mejor punto encontrado y datos visuales para dibujar el gráfico.
            
        MÉTODO solve_substitution(funcion, restriccion):
            DESPEJAR una variable de la restricción (Ej: despejar 'y').
            SUSTITUIR 'y' dentro de la 'funcion' para que solo dependa de 'x'.
            
            CALCULAR primera derivada (f').
            IGUALAR f' a cero y resolver para hallar "Puntos Críticos".
            
            CALCULAR segunda derivada (f'').
            
            PARA CADA punto crítico:
                EVALUAR f'' en el punto.
                SI f'' > 0 ENTONCES clasificar "Mínimo Local".
                SI f'' < 0 ENTONCES clasificar "Máximo Local".
                SINO clasificar "Inconclusivo".
                
            RETORNAR puntos, clasificaciones y pasos del procedimiento algebraico.
            
        MÉTODO solve_hessian(funcion_multivariable):
            CALCULAR derivada parcial respecto a 'x' (fx).
            CALCULAR derivada parcial respecto a 'y' (fy).
            
            RESOLVER sistema {fx = 0, fy = 0} para obtener "Puntos Críticos".
            
            CALCULAR segundas derivadas: fxx, fyy, fxy.
            ARMAR Matriz Hessiana con [fxx, fxy; fxy, fyy].
            
            PARA CADA punto crítico:
                EVALUAR Matriz Hessiana numéricamente.
                CALCULAR Determinante (D).
                
                SI D > 0 Y fxx > 0 ENTONCES "Mínimo Local".
                SI D > 0 Y fxx < 0 ENTONCES "Máximo Local".
                SI D < 0 ENTONCES "Punto de Silla".
                SINO "Criterio Inconclusivo".
                
            RETORNAR puntos, valores del determinante y conclusión.
            
FIN MÓDULO MATH_SOLVER
```