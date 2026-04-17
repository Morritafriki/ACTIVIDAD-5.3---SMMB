import tkinter as tk
from tkinter import messagebox, scrolledtext
import requests
import time
import cProfile
import pstats
import io

# --- CONFIGURACIÓN DE ELEMENTOS VISUALES ---
COLOR_FONDO = "#1e1e1e"
COLOR_TEXTO = "#ecf0f1"
COLOR_ROJO = "#e74c3c"
COLOR_VERDE = "#2ecc71"

class AplicacionComparativaISS:
    """
    Clase principal que gestiona la interfaz gráfica y la lógica de comparación
    de rendimiento para la obtención de datos de la ISS.
    """

    def __init__(self, ventana_raiz):
        self.raiz = ventana_raiz
        self.raiz.title("Comparador de Optimización ISS - Actividad 5.3")
        self.raiz.geometry("1100x800")
        self.raiz.configure(bg=COLOR_FONDO)
        
        self.crear_componentes_interfaz()

    def crear_componentes_interfaz(self):
        """
        Crea y organiza todos los elementos de la interfaz de usuario.
        """
        # Título Superior
        tk.Label(self.raiz, text="COMPARACIÓN DE OPTIMIZACIÓN Y RENDIMIENTO", 
                 bg=COLOR_FONDO, fg=COLOR_TEXTO, font=("Arial", 16, "bold")).pack(pady=10)

        # Contenedor Principal (Lados)
        self.marco_principal = tk.Frame(self.raiz, bg=COLOR_FONDO)
        self.marco_principal.pack(expand=True, fill="both", padx=20)

        # --- LADO IZQUIERDO: NO OPTIMIZADO ---
        self.panel_izq = tk.LabelFrame(self.marco_principal, text="❌ VERSIÓN NO OPTIMIZADA", 
                                       fg=COLOR_ROJO, bg=COLOR_FONDO, font=("Arial", 10, "bold"))
        self.panel_izq.pack(side="left", expand=True, fill="both", padx=10)

        self.info_no_opt = tk.Label(self.panel_izq, text="Estado: Esperando...", bg=COLOR_FONDO, fg="white")
        self.info_no_opt.pack(pady=5)

        self.perfil_no_opt = scrolledtext.ScrolledText(self.panel_izq, height=15, width=60, font=("Courier", 8))
        self.perfil_no_opt.pack(pady=5, padx=5)

        tk.Button(self.panel_izq, text="Ayuda", command=lambda: self.abrir_ayuda(self.obtener_datos_no_optimizado)).pack(pady=5)

        # --- LADO DERECHO: OPTIMIZADO ---
        self.panel_der = tk.LabelFrame(self.marco_principal, text="✔ VERSIÓN OPTIMIZADA", 
                                       fg=COLOR_VERDE, bg=COLOR_FONDO, font=("Arial", 10, "bold"))
        self.panel_der.pack(side="right", expand=True, fill="both", padx=10)

        self.info_opt = tk.Label(self.panel_der, text="Estado: Esperando...", bg=COLOR_FONDO, fg="white")
        self.info_opt.pack(pady=5)

        self.perfil_opt = scrolledtext.ScrolledText(self.panel_der, height=15, width=60, font=("Courier", 8))
        self.perfil_opt.pack(pady=5, padx=5)

        tk.Button(self.panel_der, text="Ayuda", command=lambda: self.abrir_ayuda(self.obtener_datos_optimizado)).pack(pady=5)

        # Botón Ejecutar
        self.boton_run = tk.Button(self.raiz, text="ACTUALIZAR Y COMPARAR", 
                                   command=self.ejecutar_procesos, bg="#34495e", fg="white", font=("Arial", 12, "bold"))
        self.boton_run.pack(pady=20)

    def obtener_datos_no_optimizado(self):
        """
        Lee datos de la API de forma ineficiente. 
        
        Usa bucles innecesarios, cálculos repetidos y estructuras de datos 
        subóptimas para demostrar un bajo rendimiento.
        
        :return: Diccionario con latitud y longitud.
        """
        # Simulación de código ineficiente: bucle pesado innecesario
        lista_basura = []
        for i in range(1000000):
            lista_basura.append(float(i))
        
        sum(lista_basura) # Cálculo repetido sin propósito
        
        # Petición simple
        peticion = requests.get("http://api.open-notify.org/iss-now.json")
        datos = peticion.json()
        
        # Procesamiento ineficiente de claves
        lat = ""
        lon = ""
        for clave, valor in datos["iss_position"].items():
            if clave == "latitude": lat = valor
            if clave == "longitude": lon = valor
            
        return {"lat": lat, "lon": lon}

    def obtener_datos_optimizado(self):
        """
        Lee datos de la API de forma eficiente.
        
        Utiliza acceso directo a diccionarios y evita procesamientos innecesarios 
        para maximizar la velocidad.
        
        :return: Diccionario con latitud y longitud.
        """
        # Petición optimizada (sin carga de CPU extra)
        try:
            respuesta = requests.get("http://api.open-notify.org/iss-now.json", timeout=5)
            posicion = respuesta.json().get("iss_position", {})
            return {"lat": posicion.get("latitude"), "lon": posicion.get("longitude")}
        except Exception as e:
            return {"error": str(e)}

    def analizar_funcion(self, funcion_a_probar):
        """
        Ejecuta cProfile sobre una función y captura los resultados de rendimiento.
        
        :param funcion_a_probar: Referencia a la función que se desea analizar.
        :return: Tupla con (resultado de la función, estadísticas de rendimiento).
        """
        perfilador = cProfile.Profile()
        perfilador.enable()
        resultado = funcion_a_probar()
        perfilador.disable()
        
        salida_texto = io.StringIO()
        estadisticas = pstats.Stats(perfilador, stream=salida_texto).sort_stats('cumulative')
        estadisticas.print_stats(20) # Mostrar las 20 llamadas principales
        return resultado, salida_texto.getvalue()

    def ejecutar_procesos(self):
        """
        Coordina la ejecución de ambas versiones, mide tiempos y actualiza la UI.
        """
        # Ejecutar versión NO OPTIMIZADA
        t0_no = time.time()
        datos_no, stats_no = self.analizar_funcion(self.obtener_datos_no_optimizado)
        t1_no = time.time() - t0_no

        # Ejecutar versión OPTIMIZADA
        t0_opt = time.time()
        datos_opt, stats_opt = self.analizar_funcion(self.obtener_datos_optimizado)
        t1_opt = time.time() - t0_opt

        # Actualizar Etiquetas
        self.info_no_opt.config(text=f"Lat: {datos_no.get('lat')} | Lon: {datos_no.get('lon')}\nTiempo: {t1_no:.4f}s | Hora: {time.strftime('%H:%M:%S')}")
        self.info_opt.config(text=f"Lat: {datos_opt.get('lat')} | Lon: {datos_opt.get('lon')}\nTiempo: {t1_opt:.4f}s | Hora: {time.strftime('%H:%M:%S')}")

        # Actualizar Cuadros cProfile
        self.perfil_no_opt.delete(1.0, tk.END)
        self.perfil_no_opt.insert(tk.END, stats_no)
        
        self.perfil_opt.delete(1.0, tk.END)
        self.perfil_opt.insert(tk.END, stats_opt)

    def abrir_ayuda(self, funcion):
        """
        Muestra en una ventana emergente los docstrings de la función seleccionada.
        
        :param funcion: La función de la cual extraer la documentación.
        """
        messagebox.showinfo("Documentación de la Función", funcion.__doc__)

if __name__ == "__main__":
    raiz = tk.Tk()
    app = AplicacionComparativaISS(raiz)
    raiz.mainloop()