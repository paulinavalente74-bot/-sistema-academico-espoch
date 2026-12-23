import os
from flask import Flask, render_template, request, redirect
import libsql

app = Flask(__name__)

# AQUÍ PEGAS TU URL Y TU TOKEN, como dice el ING
URL = "libsql://sistema-academico-paulinavalente74-bot.aws-sa-east-1.turso.io"
TOKEN = "AQUI_PEGAS_TU_TOKEN_QUE_EMPIEZA_CON_eyJhbG"

def get_db():
    return libsql.connect(URL, auth_token=TOKEN)

with get_db() as con:
    con.execute("""
        CREATE TABLE IF NOT EXISTS estudiantes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT,
            nota_medio REAL,
            nota_fin REAL,
            asistencia REAL,
            nota_recuperacion REAL,
            promedio REAL,
            resultado TEXT
        )
    """)
    con.commit()

@app.route("/")
def index():
    with get_db() as con:
        rows = con.execute("SELECT * FROM estudiantes ORDER BY id DESC").fetchall()
    estudiantes = []
    for r in rows:
        estudiantes.append({"id": r[0], "nombre": r[1], "nota_medio": r[2], "nota_fin": r[3], "asistencia": r[4], "nota_recuperacion": r[5], "promedio": r[6], "resultado": r[7]})
    total = len(estudiantes)
    aprobados = sum(1 for e in estudiantes if "APRUEBA" in e["resultado"])
    reprobados = total - aprobados
    return render_template("index.html", estudiantes=estudiantes, total=total, aprobados=aprobados, reprobados=reprobados)

@app.route("/guardar", methods=["POST"])
def guardar():
    nombre = request.form["nombre"]
    nota_medio = float(request.form["nota_medio"])
    nota_fin = float(request.form["nota_fin"])
    asistencia = float(request.form["asistencia"])
    rec_str = request.form.get("nota_recuperacion", "")
    nota_recuperacion = float(rec_str) if rec_str != "" else None
    if asistencia < 75:
        promedio = (nota_medio + nota_fin) / 2
        resultado = "REPRUEBA por falta de asistencia"
    else:
        promedio_ciclo = (nota_medio + nota_fin) / 2
        promedio = promedio_ciclo
        if promedio_ciclo < 4:
            resultado = "REPRUEBA por notas"
        elif promedio_ciclo >= 7:
            resultado = "APRUEBA"
        else:
            if nota_recuperacion is None:
                resultado = "Debe dar la prueba de recuperación"
            else:
                promedio_recuperacion = (promedio_ciclo + nota_recuperacion) / 2
                promedio = promedio_recuperacion
                if promedio_recuperacion >= 7:
                    resultado = "APRUEBA con el examen de recuperación"
                else:
                    resultado = "REPRUEBA por notas con examen de recuperación"
    with get_db() as con:
        con.execute("INSERT INTO estudiantes (nombre, nota_medio, nota_fin, asistencia, nota_recuperacion, promedio, resultado) VALUES (?, ?, ?, ?, ?, ?, ?)", (nombre, nota_medio, nota_fin, asistencia, nota_recuperacion, promedio, resultado))
        con.commit()
    return redirect("/")

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
