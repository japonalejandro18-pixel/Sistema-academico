import os
from flask import Flask, render_template, request, redirect, url_for, session

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "clave-desarrollo-sistema-academico")


@app.route("/", methods=["GET", "POST"])
def index():
    if "estudiantes" not in session:
        session["estudiantes"] = []

    error = None

    if request.method == "POST":
        try:
            nombre = request.form.get("nombre", "").strip()
            nota_medio = float(request.form.get("nota_medio", ""))
            nota_fin = float(request.form.get("nota_fin", ""))
            asistencia = float(request.form.get("asistencia", ""))

            if not nombre:
                raise ValueError("Ingrese el nombre y apellido del estudiante.")

            if not (0 <= nota_medio <= 10 and 0 <= nota_fin <= 10):
                raise ValueError("Las notas deben estar entre 0 y 10.")

            if not (0 <= asistencia <= 100):
                raise ValueError("La asistencia debe estar entre 0 y 100.")

            promedio = None
            promedio_recuperacion = None

            if asistencia < 75:
                resultado = "Reprobado por faltas"
                detalle = "No alcanza el 75 % de asistencia"
            else:
                promedio = (nota_medio + nota_fin) / 2

                if promedio < 4:
                    resultado = "Reprobado por notas"
                    detalle = "Promedio del ciclo menor a 4"
                elif promedio >= 7:
                    resultado = "Aprobado"
                    detalle = "Aprueba con las notas del ciclo"
                else:
                    nota_recuperacion = float(request.form.get("nota_recuperacion", ""))
                    if not 0 <= nota_recuperacion <= 10:
                        raise ValueError("La nota de recuperación debe estar entre 0 y 10.")

                    promedio_recuperacion = (promedio + nota_recuperacion) / 2

                    if promedio_recuperacion >= 7:
                        resultado = "Aprobado"
                        detalle = "Aprueba con el examen de recuperación"
                    else:
                        resultado = "Reprobado por notas"
                        detalle = "No alcanza 7 en recuperación"

            estudiante = {
                "nombre": nombre,
                "nota_medio": nota_medio,
                "nota_fin": nota_fin,
                "asistencia": asistencia,
                "promedio": promedio,
                "promedio_recuperacion": promedio_recuperacion,
                "resultado": resultado,
                "detalle": detalle,
            }

            estudiantes = session["estudiantes"]
            estudiantes.append(estudiante)
            session["estudiantes"] = estudiantes
            return redirect(url_for("index"))

        except ValueError as exc:
            error = str(exc)

    estudiantes = session.get("estudiantes", [])
    total = len(estudiantes)
    aprobados = sum(1 for e in estudiantes if e["resultado"] == "Aprobado")
    reprobados = total - aprobados

    return render_template(
        "index.html",
        estudiantes=estudiantes,
        total=total,
        aprobados=aprobados,
        reprobados=reprobados,
        error=error,
    )


@app.route("/limpiar", methods=["POST"])
def limpiar():
    session["estudiantes"] = []
    return redirect(url_for("index"))


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
