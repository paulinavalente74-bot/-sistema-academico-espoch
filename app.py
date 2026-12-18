from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)

estudiantes = []

@app.route('/')
def index():
    return render_template('index.html', estudiantes=estudiantes, total=len(estudiantes))

@app.route('/agregar', methods=['POST'])
def agregar():
    nombre = request.form.get('nombre')
    try:
        medio = float(request.form.get('medio_ciclo') or request.form.get('medio') or request.form.get('nota_medio') or request.form.get('nota_medio_ciclo') or request.form.get('nota1') or 0)
        fin = float(request.form.get('fin_ciclo') or request.form.get('fin') or request.form.get('nota_fin') or request.form.get('nota_fin_ciclo') or request.form.get('nota2') or 0)
        asistencia = float(request.form.get('asistencia') or 0)
        recuperacion = float(request.form.get('recuperacion') or request.form.get('nota_recuperacion') or request.form.get('recup') or 0)
    except:
        medio = fin = asistencia = recuperacion = 0

    promedio = round((medio + fin) / 2, 2)
    if promedio >= 7 and asistencia >= 75:
        estado = "Aprobado"
    elif recuperacion >= 7:
        estado = "Aprobado por recuperación"
    else:
        estado = "Reprobado"

    estudiantes.append({
        'nombre': nombre,
        'medio': medio,
        'medio_ciclo': medio,
        'nota_medio': medio,
        'nota_medio_ciclo': medio,
        'nota1': medio,
        'fin': fin,
        'fin_ciclo': fin,
        'nota_fin': fin,
        'nota_fin_ciclo': fin,
        'nota2': fin,
        'asistencia': asistencia,
        'recuperacion': recuperacion,
        'nota_recuperacion': recuperacion,
        'recup': recuperacion,
        'promedio': promedio,
        'estado': estado
    })
    return redirect(url_for('index'))

@app.route('/eliminar/<int:id>')
def eliminar(id):
    if 0 <= id < len(estudiantes):
        estudiantes.pop(id)
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True) 
