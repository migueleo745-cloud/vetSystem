from flask import Flask, render_template, request, redirect, url_for, g
import sqlite3

app = Flask(__name__)
DATABASE = 'veterinaria.db'

def get_db():
    if 'db' not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
    return g.db

@app.teardown_appcontext
def close_db(error):
    db = g.pop('db', None)
    if db:
        db.close()

@app.route('/')
def dashboard():
    db = get_db()
    total_duenos = db.execute('SELECT COUNT(*) FROM duenos').fetchone()[0]
    total_mascotas = db.execute('SELECT COUNT(*) FROM mascotas').fetchone()[0]
    citas_pendientes = db.execute("SELECT COUNT(*) FROM citas WHERE estado = 'Pendiente'").fetchone()[0]
    tratamientos_activos = db.execute("SELECT COUNT(*) FROM tratamientos").fetchone()[0]

    return render_template(
        'dashboard.html',
        section='dashboard',
        total_duenos=total_duenos,
        total_mascotas=total_mascotas,
        citas_pendientes=citas_pendientes,
        tratamientos_activos=tratamientos_activos
    )

@app.route('/duenos', methods=['GET', 'POST'])
def duenos():
    db = get_db()
    if request.method == 'POST':
        nombre = request.form['nombre']
        apellido = request.form['apellido']
        telefono = request.form['telefono']
        email = request.form['email']
        direccion = request.form['direccion']
        db.execute("INSERT INTO duenos (nombre, apellido, telefono, email, direccion) VALUES (?, ?, ?, ?, ?)",
                   (nombre, apellido, telefono, email, direccion))
        db.commit()
        return redirect(url_for('duenos'))
    dueños = db.execute('SELECT * FROM duenos').fetchall()
    return render_template('duenos.html', section='duenos', duenos=dueños)

@app.route('/editar_dueno/<int:id>', methods=['GET', 'POST'])
def editar_dueno(id):
    db = get_db()
    if request.method == 'POST':
        nombre = request.form['nombre']
        apellido = request.form['apellido']
        telefono = request.form['telefono']
        email = request.form['email']
        direccion = request.form['direccion']
        db.execute('''
            UPDATE duenos
            SET nombre = ?, apellido = ?, telefono = ?, email = ?, direccion = ?
            WHERE id_dueno = ?
        ''', (nombre, apellido, telefono, email, direccion, id))
        db.commit()
        return redirect(url_for('duenos'))
    
    dueno = db.execute('SELECT * FROM duenos WHERE id_dueno = ?', (id,)).fetchone()
    return render_template('editar_duenos.html', dueno=dueno, section='duenos')


@app.route('/eliminar_dueno/<int:id>', methods=['POST'])
def eliminar_dueno(id):
    db = get_db()
    db.execute('DELETE FROM duenos WHERE id_dueno=?', (id,))
    db.commit()
    return redirect(url_for('duenos'))

@app.route('/mascotas', methods=['GET', 'POST'])
def mascotas():
    db = get_db()
    if request.method == 'POST':
        nombre = request.form['nombre']
        especie = request.form['especie']
        raza = request.form['raza']
        edad = request.form['edad']
        peso = request.form['peso']
        id_dueno = request.form['id_dueno']
        db.execute("INSERT INTO mascotas (nombre, especie, raza, edad, peso, id_dueno) VALUES (?, ?, ?, ?, ?, ?)",
                   (nombre, especie, raza, edad, peso, id_dueno))
        db.commit()
        return redirect(url_for('mascotas'))
    mascotas = db.execute('SELECT m.*, d.nombre || " " || d.apellido as dueno_nombre FROM mascotas m JOIN duenos d ON m.id_dueno = d.id_dueno').fetchall()
    duenos = db.execute('SELECT * FROM duenos').fetchall()
    return render_template('mascotas.html', section='mascotas', mascotas=mascotas, duenos=duenos)

@app.route('/editar_mascota/<int:id>', methods=['GET', 'POST'])
def editar_mascota(id):
    db = get_db()
    if request.method == 'POST':
        db.execute('''
            UPDATE mascotas SET nombre=?, especie=?, raza=?, edad=?, peso=?, id_dueno=?
            WHERE id_mascota=?
        ''', (
            request.form['nombre'],
            request.form['especie'],
            request.form['raza'],
            request.form['edad'],
            request.form['peso'],
            request.form['id_dueno'],
            id
        ))
        db.commit()
        return redirect(url_for('mascotas'))

    mascota = db.execute('SELECT * FROM mascotas WHERE id_mascota = ?', (id,)).fetchone()
    duenos = db.execute('SELECT * FROM duenos').fetchall()
    return render_template('editar_mascota.html', mascota=mascota, duenos=duenos, section='mascotas')

@app.route('/eliminar_mascota/<int:id>', methods=['POST'])
def eliminar_mascota(id):
    db = get_db()
    db.execute('DELETE FROM mascotas WHERE id_mascota = ?', (id,))
    db.commit()
    return redirect(url_for('mascotas'))

@app.route('/citas', methods=['GET', 'POST'])
def citas():
    db = get_db()
    if request.method == 'POST':
        fecha = request.form['fecha']
        hora = request.form['hora']
        id_mascota = request.form['id_mascota']
        motivo = request.form['motivo']
        estado = request.form['estado']
        observaciones = request.form['observaciones']
        db.execute("INSERT INTO citas (fecha, hora, id_mascota, motivo, estado, observaciones) VALUES (?, ?, ?, ?, ?, ?)",
                   (fecha, hora, id_mascota, motivo, estado, observaciones))
        db.commit()
        return redirect(url_for('citas'))
    citas = db.execute('''
        SELECT c.*, m.nombre as nombre_mascota 
        FROM citas c 
        JOIN mascotas m ON c.id_mascota = m.id_mascota
    ''').fetchall()
    mascotas = db.execute('SELECT * FROM mascotas').fetchall()
    return render_template('citas.html', section='citas', citas=citas, mascotas=mascotas)

@app.route('/editar_cita/<int:id>', methods=['GET', 'POST'])
def editar_cita(id):
    db = get_db()
    if request.method == 'POST':
        db.execute('''
            UPDATE citas SET fecha=?, hora=?, id_mascota=?, motivo=?, estado=?, observaciones=?
            WHERE id_cita=?
        ''', (
            request.form['fecha'],
            request.form['hora'],
            request.form['id_mascota'],
            request.form['motivo'],
            request.form['estado'],
            request.form['observaciones'],
            id
        ))
        db.commit()
        return redirect(url_for('citas'))

    cita = db.execute('SELECT * FROM citas WHERE id_cita = ?', (id,)).fetchone()
    mascotas = db.execute('SELECT * FROM mascotas').fetchall()
    return render_template('editar_cita.html', cita=cita, mascotas=mascotas, section='citas')

@app.route('/eliminar_cita/<int:id>', methods=['POST'])
def eliminar_cita(id):
    db = get_db()
    db.execute('DELETE FROM citas WHERE id_cita = ?', (id,))
    db.commit()
    return redirect(url_for('citas'))

@app.route('/tratamientos', methods=['GET', 'POST'])
def tratamientos():
    db = get_db()
    if request.method == 'POST':
        id_cita = request.form['id_cita']
        descripcion = request.form['descripcion']
        medicamentos = request.form['medicamentos']
        costo = request.form['costo']
        dosis = request.form['dosis']
        duracion = request.form['duracion']
        db.execute("INSERT INTO tratamientos (id_cita, descripcion, medicamentos, costo, dosis, duracion) VALUES (?, ?, ?, ?, ?, ?)",
                   (id_cita, descripcion, medicamentos, costo, dosis, duracion))
        db.commit()
        return redirect(url_for('tratamientos'))
    tratamientos = db.execute('''
        SELECT t.*, m.nombre || " - " || c.fecha || " " || c.hora as cita_info 
        FROM tratamientos t 
        JOIN citas c ON t.id_cita = c.id_cita 
        JOIN mascotas m ON c.id_mascota = m.id_mascota
    ''').fetchall()
    citas = db.execute('''
        SELECT c.id_cita, m.nombre || " - " || c.fecha || " " || c.hora as info 
        FROM citas c 
        JOIN mascotas m ON c.id_mascota = m.id_mascota
    ''').fetchall()
    return render_template('tratamientos.html', section='tratamientos', tratamientos=tratamientos, citas=citas)

@app.route('/editar_tratamiento/<int:id>', methods=['GET', 'POST'])
def editar_tratamiento(id):
    db = get_db()
    if request.method == 'POST':
        db.execute('''
            UPDATE tratamientos
            SET id_cita=?, costo=?, dosis=?, duracion=?, descripcion=?, medicamentos=?
            WHERE id_tratamiento=?
        ''', (
            request.form['id_cita'],
            request.form['costo'],
            request.form['dosis'],
            request.form['duracion'],
            request.form['descripcion'],
            request.form['medicamentos'],
            id
        ))
        db.commit()
        return redirect(url_for('tratamientos'))

    tratamiento = db.execute('SELECT * FROM tratamientos WHERE id_tratamiento = ?', (id,)).fetchone()
    citas = db.execute('SELECT id_cita, fecha || " - " || motivo AS info FROM citas').fetchall()
    return render_template('editar_tratamiento.html', tratamiento=tratamiento, citas=citas)

@app.route('/eliminar_tratamiento/<int:id>', methods=['POST'])
def eliminar_tratamiento(id):
    db = get_db()
    db.execute('DELETE FROM tratamientos WHERE id_tratamiento = ?', (id,))
    db.commit()
    return redirect(url_for('tratamientos'))

if __name__ == '__main__':
    app.run(debug=True)
