import os
from flask import Flask, render_template, request, redirect, url_for, session

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "clave-local-para-desarrollo")


def evaluar_estudiante(nombre, nota_medio, nota_fin, asistencia, nota_recuperacion=None):
    promedio = (nota_medio + nota_fin) / 2

    if asistencia < 75:
        return {
            "nombre": nombre,
            "nota_medio": nota_medio,
            "nota_fin": nota_fin,
            "asistencia": asistencia,
            "promedio": round(promedio, 2),
            "recuperacion": "No aplica",
            "resultado": "Reprueba por faltas",
            "estado": "Reprobado",
        }

    if promedio >= 7:
        return {
            "nombre": nombre,
            "nota_medio": nota_medio,
            "nota_fin": nota_fin,
            "asistencia": asistencia,
            "promedio": round(promedio, 2),
            "recuperacion": "No aplica",
            "resultado": "Aprueba con las notas de medio ciclo y fin de ciclo",
            "estado": "Aprobado",
        }

    if promedio >= 4:
        if nota_recuperacion is None:
            raise ValueError("Se necesita la nota de recuperación.")

        promedio_recuperacion = (promedio + nota_recuperacion) / 2
        aprobado = promedio_recuperacion >= 7
        return {
            "nombre": nombre,
            "nota_medio": nota_medio,
            "nota_fin": nota_fin,
            "asistencia": asistencia,
            "promedio": round(promedio, 2),
            "recuperacion": nota_recuperacion,
            "promedio_recuperacion": round(promedio_recuperacion, 2),
            "resultado": (
                "Aprueba con el examen de recuperación"
                if aprobado
                else "Reprueba por notas con examen de recuperación"
            ),
            "estado": "Aprobado" if aprobado else "Reprobado",
        }

    return {
        "nombre": nombre,
        "nota_medio": nota_medio,
        "nota_fin": nota_fin,
        "asistencia": asistencia,
        "promedio": round(promedio, 2),
        "recuperacion": "No aplica",
        "resultado": "Reprueba por notas",
        "estado": "Reprobado",
    }


@app.route("/", methods=["GET", "POST"])
def index():
    estudiantes = session.get("estudiantes", [])
    error = None

    if request.method == "POST":
        try:
            nombre = request.form.get("nombre", "").strip()
            if not nombre:
                raise ValueError("Ingrese el nombre y apellido del estudiante.")

            nota_medio = float(request.form.get("nota_medio", ""))
            nota_fin = float(request.form.get("nota_fin", ""))
            asistencia = float(request.form.get("asistencia", ""))

            if not (0 <= nota_medio <= 10 and 0 <= nota_fin <= 10):
                raise ValueError("Las notas de medio ciclo y fin de ciclo deben estar entre 0 y 10.")
            if not 0 <= asistencia <= 100:
                raise ValueError("La asistencia debe estar entre 0 y 100.")

            promedio = (nota_medio + nota_fin) / 2
            nota_recuperacion = None

            if asistencia >= 75 and 4 <= promedio < 7:
                valor_recuperacion = request.form.get("nota_recuperacion", "").strip()
                if valor_recuperacion == "":
                    raise ValueError("Este estudiante necesita una nota de recuperación.")
                nota_recuperacion = float(valor_recuperacion)
                if not 0 <= nota_recuperacion <= 10:
                    raise ValueError("La nota de recuperación debe estar entre 0 y 10.")

            resultado = evaluar_estudiante(
                nombre, nota_medio, nota_fin, asistencia, nota_recuperacion
            )
            estudiantes.append(resultado)
            session["estudiantes"] = estudiantes
            session.modified = True
            return redirect(url_for("index"))

        except ValueError as exc:
            error = str(exc) or "Revise los datos ingresados."

    total = len(estudiantes)
    aprobados = sum(1 for e in estudiantes if e["estado"] == "Aprobado")
    reprobados = sum(1 for e in estudiantes if e["estado"] == "Reprobado")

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
    session.pop("estudiantes", None)
    return redirect(url_for("index"))


if __name__ == "__main__":
    puerto = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=puerto, debug=True)
