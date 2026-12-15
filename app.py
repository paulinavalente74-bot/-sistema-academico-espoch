import os
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)
estudiantes = []

def calcular_resultado(nombre, nota_medio, nota_fin, asistencia, nota_recuperacion):
    if asistencia < 75:
        return f"{nombre} REPRUEBA por falta de asistencia", "reprobado", None
    else:
        promedio_ciclo = (nota_medio + nota_fin) / 2
        if promedio_ciclo < 4:
            return f"{nombre} REPRUEBA por notas. Promedio: {promedio_ciclo}", "reprobado", promedio_ciclo
        elif promedio_ciclo >= 7:
            return f"{nombre} APRUEBA. Promedio: {promedio_ciclo}", "aprobado", promedio_ciclo
        else:
            if nota_recuperacion is None:
                return f"{nombre} debe dar la prueba de recuperación. Promedio: {promedio_ciclo}", "pendiente", promedio_ciclo
            promedio_rec = (promedio_ciclo + nota_recuperacion) / 2
            if promedio_rec >= 7:
                return f"{nombre} APRUEBA con recuperación. Promedio final: {promedio_rec}", "aprobado", promedio_rec
            else:
                return f"{nombre} REPRUEBA con recuperación. Promedio final: {promedio_rec}", "reprobado", promedio_rec

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        nombre = request.form.get("nombre")
        nota_medio = float(request.form.get("nota_medio"))
        nota_fin = float(request.form.get("nota_fin"))
        asistencia = float(request.form.get("asistencia"))
        rec_texto = request.form.get("recuperacion")
        nota_rec = float(rec_texto) if rec_texto else None
        mensaje, estado, promedio = calcular_resultado(nombre, nota_medio, nota_fin, asistencia, nota_rec)
        estudiantes.append({"nombre": nombre, "medio": nota_medio, "fin": nota_fin, "asistencia": asistencia, "promedio": promedio, "mensaje": mensaje, "estado": estado})
        return redirect(url_for("index"))
    total = len(estudiantes)
    aprobados = sum(1 for e in estudiantes if e["estado"] == "aprobado")
    reprobados = sum(1 for e in estudiantes if e["estado"] == "reprobado")
    return render_template("index.html", estudiantes=estudiantes, total=total, aprobados=aprobados, reprobados=reprobados)

@app.route("/limpiar")
def limpiar():
    estudiantes.clear()
    return redirect(url_for("index"))

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
