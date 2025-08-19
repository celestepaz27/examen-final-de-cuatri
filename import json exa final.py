import json
import pyodbc

# ---------------- FUNCIONES ----------------

def leer_json(archivo):
    """Lee el archivo JSON y devuelve la lista de estudiantes"""
    with open(archivo, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data["estudiantes"]

def buscar_estudiante(lista, nombre):
    """Busca estudiante por nombre (limpiando caracteres especiales)"""
    for est in lista:
        nombre_limpio = est["nombre"].replace("@","A").replace("0","O").replace("1","I").strip()
        if nombre.lower() in nombre_limpio.lower():
            return est["consecutivo"]
    raise ValueError("❌ Estudiante no encontrado")

def calcular_pk(consecutivo):
    """Aplica la fórmula matemática para obtener la PK"""
    return (consecutivo % 42) + 1

def consultar_bd(pk):
    """Busca la frase en la base de datos de forma segura"""
    try:
        with pyodbc.connect(
            'DRIVER={SQL Server};SERVER=localhost;DATABASE=ExamenFinal;Trusted_Connection=yes;'
        ) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT mensaje, mision_1, mision_2, mision_3 FROM estudiante WHERE id = ?",
                (pk,)
            )
            row = cursor.fetchone()
            
            if row is None:
                raise ValueError(f"❌ No se encontró estudiante con ID {pk}")
            
            return row

    except pyodbc.Error as e:
        raise ConnectionError(f"Error de base de datos: {e}")

def resolver_mision(mensaje, misiones):
    """Corrige la frase según instrucciones usando un diccionario de acciones"""
    acciones = {
        "espacios al inicio": lambda s: s.lstrip(),
        "guiones": lambda s: s.replace("-", " "),
        "caracteres especiales": lambda s: s.strip("*#@$&"),
        "capitalización": lambda s: s.capitalize(),
        "punto final": lambda s: s if s.endswith(".") else s + "."
    }

    frase = mensaje
    funciones_usadas = []

    for tarea in misiones:
        if not tarea:
            continue  # Ignorar misiones vacías
        for clave, func in acciones.items():
            if clave in tarea.lower():
                frase = func(frase)
                funciones_usadas.append(clave)

    return frase, funciones_usadas

# ---------------- MAIN ----------------

def main():
    try:
        estudiantes = leer_json("archivo1.json")

        nombre = input("Ingrese el nombre a buscar: ")
        consecutivo = buscar_estudiante(estudiantes, nombre)

        pk = calcular_pk(consecutivo)
        print(f"🔑 PK calculada = {pk}")

        try:
            row = consultar_bd(pk)
        except ValueError as ve:
            print(ve)
            return
        except ConnectionError as ce:
            print(ce)
            return

        mensaje, m1, m2, m3 = row
        print("📝 Frase original:", mensaje)

        misiones = [m if m else "" for m in [m1, m2, m3]]
        frase_final, usadas = resolver_mision(mensaje, misiones)
                # Mostrar resultados finales
        print("✅ Frase corregida:", frase_final)
        print("🔧 Funciones de cadena usadas:", usadas)

    except FileNotFoundError:
        print("❌ Error: El archivo JSON no se encontró")
    except ValueError as e:
        print("❌ Error:", e)
    except Exception as e:
        print("❌ Ocurrió un error inesperado:", e)

# ---------------- EJECUCIÓN ----------------

if __name__ == "__main__":
    main()

        
