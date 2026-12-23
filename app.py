import os
from flask import Flask, render_template, request, redirect
import requests

app = Flask(__name__)

# PEGA AQUÍ TU URL Y TOKEN
TURSO_URL = "libsql://sistema-academico-paulinavalente74-bot.aws-sa-east-1.turso.io"
TURSO_TOKEN = "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJhIjoicnciLCJpYXQiOjE3OTc5OTI1NjcsImlkIjoiMDFhMjljMDctNjYwMS03OTMxLWFlYTEtYTIwZWMzZDAxMzUyIiwia2lkIjoiSExSLWR5YS1fMGU4eEZiejE1Zzd6cHA4V3FhYWkwb1VzWVpvd25EeUFmZyIsInJpZCI6ImE2NmNmMGMwLTM2ODktNDFiOC05ODA4LWY3YTBjMjdjYjUwZiJ9.K_qFz_DfeE5aOsRhSwNTZ9qyiKgrTWGrMZyfEZvS0L06addPYFjgXpypBqGmDAlv8FYbwUP3p60dmZErCe7bBw"

# Convertir libsql:// a https:// para la API HTTP
HTTP_URL = TURSO_URL.replace("libsql://", "https://") + "/v2/pipeline"
HEADERS = {"Authorization": f"Bearer {TURSO_TOKEN}", "Content-Type": "application/json"}

def db(sql, args=[]):
    # args: lista de valores para los ?
    stmt = {"sql": sql}
    if args:
        stmt["args"] = [{"type": "text", "value": str(a)} if isinstance(a, str) else {"type": "float", "value": float(a)} if a is not None else {"type": "null"} for a in args]
    r = requests.post(HTTP_URL, headers=HEADERS, json={"requests": [{"type": "execute", "stmt": stmt}, {"type": "close"}]})
    data = r.json()
    return data

# Crear tabla
db("CREATE TABLE IF NOT EXISTS estudiantes (id INTEGER PRIMARY KEY AUTOINCREMENT, nombre TEXT, nota_medio REAL, nota_fin REAL, asistencia REAL, nota_recuperacion REAL, promedio REAL, resultado TEXT)")

@app.route("/")
def index():
    res = db("SELECT * FROM estudiantes ORDER BY id DESC")
    rows = []
    try:
        # Turso devuelve rows en results[0].response.result.rows
        rows = res["results"][0]["response"]["result"]["rows"]
    except:
        rows = []
    estudiantes = []
    for r in rows:
        # cada fila viene como lista de {value: ...}
        vals = [c.get("value") if isinstance(c, dict) else c for c in r]
        estudiantes.append({"id": vals[0], "nombre": vals[1], "nota_medio": vals[2], "nota_fin": vals[3], "asistencia": vals[4], "nota_recuperacion": vals[5], "promedio": vals[6], "resultado": vals[7]})
    total = len(estudiantes)
    aprobados = sum(1 for e in estudiantes if e["resultado"] and "APRUEBA" in str(e["resultado"]))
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
    db("INSERT INTO estudiantes (nombre, nota_medio, nota_fin, asistencia, nota_recuperacion, promedio, resultado) VALUES (?, ?, ?, ?, ?, ?, ?)", [nombre, nota_medio, nota_fin, asistencia, nota_recuperacion, promedio, resultado])
    return redirect("/")

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
