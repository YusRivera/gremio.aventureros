import sqlite3

DB_NAME = 'gremio_aventureros.db'

def crear_base_de_datos(db_name):
    """Crea la conexión y el esquema de la base de datos."""
    conn = sqlite3.connect(db_name)
    cursor = conn.cursor()

    cursor.execute("PRAGMA foreign_keys = ON;")

    print("Creando tablas...")

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS heroes (
        id INTEGER PRIMARY KEY,
        nombre TEXT NOT NULL UNIQUE,
        clase TEXT NOT NULL,
        nivel_experiencia INTEGER NOT NULL CHECK(nivel_experiencia >= 1)
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS misiones (
        id INTEGER PRIMARY KEY,
        nombre TEXT NOT NULL,
        dificultad TEXT NOT NULL CHECK(dificultad IN ('Fácil', 'Media', 'Difícil', 'Épica')),
        localizacion TEXT NOT NULL,
        recompensa_oro INTEGER NOT NULL CHECK(recompensa_oro > 0)
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS monstruos (
        id INTEGER PRIMARY KEY,
        nombre TEXT NOT NULL,
        tipo TEXT NOT NULL,
        nivel_amenaza INTEGER NOT NULL CHECK(nivel_amenaza BETWEEN 1 AND 10)
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS misiones_heroes (
        mision_id INTEGER NOT NULL,
        heroe_id INTEGER NOT NULL,
        FOREIGN KEY (mision_id) REFERENCES misiones(id) ON DELETE CASCADE,
        FOREIGN KEY (heroe_id) REFERENCES heroes(id) ON DELETE CASCADE,
        PRIMARY KEY (mision_id, heroe_id) -- Clave primaria compuesta para asegurar unicidad
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS misiones_monstruos (
        mision_id INTEGER NOT NULL,
        monstruo_id INTEGER NOT NULL,
        cantidad_enfrentada INTEGER NOT NULL CHECK(cantidad_enfrentada > 0),
        FOREIGN KEY (mision_id) REFERENCES misiones(id) ON DELETE CASCADE,
        FOREIGN KEY (monstruo_id) REFERENCES monstruos(id) ON DELETE CASCADE,
        PRIMARY KEY (mision_id, monstruo_id) -- Clave primaria compuesta para asegurar unicidad
    )
    """)

    conn.commit()
    conn.close()
    print("Esquema de la base de datos creado exitosamente.")

def insertar_datos_ejemplo(db_name):
    """Inserta datos de prueba en todas las tablas."""
    conn = sqlite3.connect(db_name)
    cursor = conn.cursor()
    print("\nInsertando datos de ejemplo...")

    heroes_data = [
        ('Anya', 'Guerrera', 5),
        ('Zylos', 'Mago', 7),
        ('Lysandra', 'Arquera', 3)
    ]
    cursor.executemany("INSERT INTO heroes (nombre, clase, nivel_experiencia) VALUES (?, ?, ?)", heroes_data)

    monstruos_data = [
        ('Goblin', 'Humanoide', 2), 
        ('Araña Gigante', 'Bestia', 4),
        ('Espectro', 'No-muerto', 6) 
    ]
    cursor.executemany("INSERT INTO monstruos (nombre, tipo, nivel_amenaza) VALUES (?, ?, ?)", monstruos_data)

    misiones_data = [
        ('Limpieza de la Cueva del Eco', 'Fácil', 'Bosque de las Sombras', 150), 
        ('Asalto a la Torre del Nigromante', 'Difícil', 'Montañas Perdidas', 800) 
    ]
    cursor.executemany("INSERT INTO misiones (nombre, dificultad, localizacion, recompensa_oro) VALUES (?, ?, ?, ?)", misiones_data)
    
    misiones_heroes_data = [
        (1, 1), 
        (1, 3), 
        (2, 1), 
        (2, 2) 
    ]
    cursor.executemany("INSERT INTO misiones_heroes (mision_id, heroe_id) VALUES (?, ?)", misiones_heroes_data)


    misiones_monstruos_data = [
        (1, 1, 5),
        (1, 2, 2), 
        (2, 3, 3) 
    ]
    cursor.executemany("INSERT INTO misiones_monstruos (mision_id, monstruo_id, cantidad_enfrentada) VALUES (?, ?, ?)", misiones_monstruos_data)

    conn.commit()
    conn.close()
    print("Datos insertados exitosamente.")


def consultar_participacion_heroe(db_name, heroe_nombre):
    """Consulta todas las misiones en las que participó un héroe."""
    conn = sqlite3.connect(db_name)
    cursor = conn.cursor()
    
    print(f"\n--- Misiones completadas por {heroe_nombre} ---")
    
    query = """
    SELECT
        m.nombre, m.dificultad, m.recompensa_oro
    FROM
        heroes AS h
    INNER JOIN
        misiones_heroes AS mh ON h.id = mh.heroe_id
    INNER JOIN
        misiones AS m ON mh.mision_id = m.id
    WHERE
        h.nombre = ?;
    """
    cursor.execute(query, (heroe_nombre,))
    
    resultados = cursor.fetchall()
    
    if resultados:
        for nombre, dificultad, recompensa in resultados:
            print(f"- Misión: {nombre} | Dificultad: {dificultad} | Recompensa: {recompensa}g")
    else:
        print(f"No se encontraron misiones para {heroe_nombre}.")

    conn.close()

def consultar_monstruos_mision(db_name, mision_nombre):
    """Consulta los monstruos enfrentados en una misión específica."""
    conn = sqlite3.connect(db_name)
    cursor = conn.cursor()
    
    print(f"\n--- Monstruos enfrentados en '{mision_nombre}' ---")
    
    query = """
    SELECT
        mo.nombre, mo.tipo, mo.nivel_amenaza, mm.cantidad_enfrentada
    FROM
        misiones AS mi
    INNER JOIN
        misiones_monstruos AS mm ON mi.id = mm.mision_id
    INNER JOIN
        monstruos AS mo ON mm.monstruo_id = mo.id
    WHERE
        mi.nombre = ?;
    """
    cursor.execute(query, (mision_nombre,))
    
    resultados = cursor.fetchall()
    
    if resultados:
        for nombre, tipo, nivel, cantidad in resultados:
            print(f"- {cantidad}x {nombre} ({tipo}) | Nivel Amenaza: {nivel}")
    else:
        print(f"No se encontraron monstruos para la misión '{mision_nombre}'.")
        
    conn.close()


if __name__ == "__main__":
    
    try:
        crear_base_de_datos(DB_NAME)
        insertar_datos_ejemplo(DB_NAME)

        consultar_participacion_heroe(DB_NAME, 'Anya')
        consultar_participacion_heroe(DB_NAME, 'Lysandra')
        consultar_participacion_heroe(DB_NAME, 'Zylos')
        
        consultar_monstruos_mision(DB_NAME, 'Limpieza de la Cueva del Eco')
        consultar_monstruos_mision(DB_NAME, 'Asalto a la Torre del Nigromante')
        
    except sqlite3.Error as e:
        print(f"\n❌ ERROR de SQLite: {e}")
    
    print("\nPrograma finalizado.")