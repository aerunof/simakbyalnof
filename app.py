from flask import Flask, render_template, request, redirect, flash, send_file
from flask_sqlalchemy import SQLAlchemy
import time
import re
import csv
import json

app = Flask(__name__)
print("APP TERBARU BERHASIL DIBACA")
app.secret_key = 'uas_manajemen_mahasiswa'

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///mahasiswa.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# =====================
# MODEL MAHASISWA (OOP)
# =====================

class Mahasiswa(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nim = db.Column(db.String(20), unique=True, nullable=False)
    nama = db.Column(db.String(100), nullable=False)
    jurusan = db.Column(db.String(100), nullable=False)

# =====================
# HOME / READ
# =====================

@app.route('/')
def home():

    mahasiswa = Mahasiswa.query.all()

    return render_template(
        'index.html',
        mahasiswa=mahasiswa
    )

# =====================
# CREATE
# =====================

@app.route('/tambah', methods=['GET', 'POST'])
def tambah():

    if request.method == 'POST':

        nim = request.form['nim']
        nama = request.form['nama']
        jurusan = request.form['jurusan']

        if not re.match(r'^\d+$', nim):
            flash('NIM hanya boleh angka!', 'danger')
            return redirect('/tambah')

        if not re.match(r'^[A-Za-z\s]+$', nama):
            flash('Nama hanya boleh huruf dan spasi!', 'danger')
            return redirect('/tambah')

        try:

            mahasiswa = Mahasiswa(
                nim=nim,
                nama=nama,
                jurusan=jurusan
            )

            db.session.add(mahasiswa)
            db.session.commit()

            flash('Data berhasil ditambahkan!', 'success')

            return redirect('/')

        except Exception:

            db.session.rollback()

            flash('Terjadi kesalahan saat menyimpan data!', 'danger')

            return redirect('/tambah')

    return render_template('tambah.html')

# =====================
# UPDATE
# =====================

@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit(id):

    mahasiswa = Mahasiswa.query.get_or_404(id)

    if request.method == 'POST':

        mahasiswa.nim = request.form['nim']
        mahasiswa.nama = request.form['nama']
        mahasiswa.jurusan = request.form['jurusan']

        db.session.commit()

        flash('Data berhasil diupdate!', 'success')

        return redirect('/')

    return render_template(
        'edit.html',
        mahasiswa=mahasiswa
    )

# =====================
# DELETE
# =====================

@app.route('/hapus/<int:id>')
def hapus(id):

    mahasiswa = Mahasiswa.query.get_or_404(id)

    db.session.delete(mahasiswa)
    db.session.commit()

    flash('Data berhasil dihapus!', 'warning')

    return redirect('/')

# =====================
# SEARCH (LINEAR SEARCH)
# =====================

@app.route('/cari', methods=['GET', 'POST'])
def cari():

    hasil = []
    waktu = 0

    if request.method == 'POST':

        keyword = request.form['keyword']

        data = Mahasiswa.query.all()

        start = time.perf_counter()

        for mhs in data:
            if keyword.lower() in mhs.nama.lower() or keyword.lower() in mhs.nim.lower():
                hasil.append(mhs)

        end = time.perf_counter()

        waktu = end - start

        return render_template(
            'cari.html',
            hasil=hasil,
            waktu=waktu,
            keyword=keyword
        )

    return render_template(
        'cari.html',
        hasil=[],
        waktu=0
    )

# =====================
# IMPORT CSV
# =====================

@app.route('/import_csv', methods=['GET', 'POST'])
def import_csv():

    if request.method == 'POST':

        file = request.files['file']

        try:

            csv_file = csv.DictReader(
                file.stream.read().decode("utf-8").splitlines()
            )

            for row in csv_file:

                mahasiswa = Mahasiswa(
                    nim=row['nim'],
                    nama=row['nama'],
                    jurusan=row['jurusan']
                )

                db.session.add(mahasiswa)

            db.session.commit()

            flash('Import CSV berhasil!', 'success')

            return redirect('/')

        except Exception:

            db.session.rollback()

            flash('Format CSV tidak valid!', 'danger')

            return redirect('/import_csv')

    return render_template('import_csv.html')

# =====================
# EXPORT CSV
# =====================

@app.route('/export_csv')
def export_csv():

    data = Mahasiswa.query.all()

    with open('mahasiswa_export.csv', 'w', newline='', encoding='utf-8') as file:

        writer = csv.writer(file)

        writer.writerow([
            'id',
            'nim',
            'nama',
            'jurusan'
        ])

        for mhs in data:

            writer.writerow([
                mhs.id,
                mhs.nim,
                mhs.nama,
                mhs.jurusan
            ])

    return send_file(
        'mahasiswa_export.csv',
        as_attachment=True
    )

# =====================
# EXPORT JSON
# =====================

@app.route('/export_json')
def export_json():

    data = Mahasiswa.query.all()

    hasil = []

    for mhs in data:

        hasil.append({
            'id': mhs.id,
            'nim': mhs.nim,
            'nama': mhs.nama,
            'jurusan': mhs.jurusan
        })

    with open('mahasiswa_export.json', 'w', encoding='utf-8') as file:

        json.dump(
            hasil,
            file,
            indent=4,
            ensure_ascii=False
        )

    return send_file(
        'mahasiswa_export.json',
        as_attachment=True
    )
# =====================
# BUBBLE SORT
# =====================

@app.route('/sort')
def sort_data():

    data = Mahasiswa.query.all()

    n = len(data)

    for i in range(n):
        for j in range(0, n-i-1):

            if data[j].nama.lower() > data[j+1].nama.lower():

                data[j], data[j+1] = data[j+1], data[j]

    flash('Data berhasil diurutkan menggunakan Bubble Sort!', 'success')

    return render_template(
        'index.html',
        mahasiswa=data
    )
# =====================
# RUN APP
# =====================

import os

if __name__ == '__main__':

    with app.app_context():
        db.create_all()

    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)