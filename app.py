st.set_page_config(layout="wide", page_title="Buscador") st.title("CirOnsite")
Rutas de carpetas en Windows
carpetas = [ r"C:\Users\C\Documents\1_Pruebas\Sql\Base de datos", r"C:\Users\C\Documents\1_Pruebas\Sql\Stock Activos" ]
Definimos la lista maestra de columnas (Agregamos 'CAJA' aquí)
COLUMNAS_CIRO = [ 'ID', 'CLAVE', 'EMPRESA_ONSITE', 'SUCURSAL_RAZON_SOCIAL', 'TERMINAL_SERIE', 'LOCALIDAD', 'LOCALIDAD_PROVINCIA', 'LOCALIDAD_ID_TECNICO', 'TIPO_SERVICIO', 'ESTADO', 'FECHA_INGRESO', 'OBVSERVACION_UBICACION', 'TECNICO_ASIGNADO', 'INFORME_TECNICO', 'CODIGO_ACTIVO_RETIRADO1', 'EVIDENCIA 1', 'EVIDENCIA 2', 'CAJA' # <-- Nueva columna para saber dónde está guardado ]
2. EL MOTOR DE BÚSQUEDA ⚙️
def buscar_serial_en_archivos(serial_objetivo): for carpeta in carpetas: if not os.path.exists(carpeta): continue
    # Filtramos solo archivos CSV y Excel
    archivos = [f for f in os.listdir(carpeta) if f.endswith(('.csv', '.xlsx'))]
    
    for nombre in archivos:
        ruta = os.path.join(carpeta, nombre)
        try:
            # Lectura flexible según extensión
            if nombre.endswith('.csv'):
                # sep=None detecta si el archivo usa , o ; automáticamente
                df = pd.read_csv(ruta, sep=None, engine='python', encoding='latin-1')
            else:
                df = pd.read_excel(ruta)

            # Normalizamos nombres de columnas (MAYÚSCULAS y sin espacios)
            df.columns = [str(c).strip().upper() for c in df.columns]

            # Columnas donde podría estar el serial
            columnas_id = ['SERIAL', 'TERMINAL_SERIE', 'CODIGO_ACTIVO_RETIRADO1']
            
            # Buscamos cuál de estas columnas existe en el archivo actual
            col_encontrada = next((c for c in columnas_id if c in df.columns), None)

            if col_encontrada:
                # Limpiamos los datos de la columna encontrada
                df[col_encontrada] = df[col_encontrada].astype(str).str.strip()
                
                # Buscamos el serial que escribió el usuario
                match = df[df[col_encontrada] == str(serial_objetivo).strip()]
                
                if not match.empty:
                    # Extraemos solo las columnas que el usuario pidió (si existen en el archivo)
                    columnas_presentes = [c for c in COLUMNAS_CIRO if c in df.columns]
                    
                    # Retornamos la primera fila encontrada y el nombre del archivo
                    return match[columnas_presentes].iloc[0], nombre
        except:
            continue
return None, None
3. INTERFAZ DE USUARIO 🎨
texto_entrada = st.text_area("📋 Seriales a rastrear", height=150, help="Pega uno o varios seriales, uno por línea.")
if st.button("🔍 Iniciar Búsqueda") and texto_entrada: # Convertimos el texto del área en una lista limpia de seriales lista_seriales = [s.strip() for s in texto_entrada.split("\n") if s.strip()] resultados_lista = []
with st.spinner("Buscando información detallada..."):
    for s_query in lista_seriales:
        datos, origen = buscar_serial_en_archivos(s_query)
        
        if datos is not None:
            # Convertimos la fila a un diccionario para agregarle el origen
            info_dict = datos.to_dict()
            info_dict['ARCHIVO_ORIGEN'] = origen
            resultados_lista.append(info_dict)

# Si encontramos algo, lo mostramos en una tabla
if resultados_lista:
    df_final = pd.DataFrame(resultados_lista)
    
    # Filtramos las columnas finales para que aparezcan en el orden de COLUMNAS_CIRO
    cols_finales = [c for c in COLUMNAS_CIRO if c in df_final.columns] + ['ARCHIVO_ORIGEN']
    
    st.success(f"Se encontraron {len(df_final)} de {len(lista_seriales)} equipos.")
    st.dataframe(df_final[cols_finales], use_container_width=True)
else:
    st.error("❌ No se encontró información con esos criterios.")