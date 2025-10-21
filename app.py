from flask import Flask, render_template, request, Response, redirect, url_for, session
from ultralytics import YOLO
import cv2
import os
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'your-secret-key-here-change-this-to-random-string'

model = YOLO("best_tomato_baru8s.pt")

UPLOAD_FOLDER = 'static/uploads'
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

# === DATABASE SOLUSI PENANGANAN PENYAKIT TOMAT ===
DISEASE_SOLUTIONS = {
    'Early Blight': {
        'name': 'Early Blight (Hawar Daun Awal)',
        'symptoms': [
            'Bercak coklat kehitaman berbentuk lingkaran konsentris (target spot) pada daun',
            'Bercak dimulai dari daun bawah dan menyebar ke atas',
            'Daun menguning di sekitar bercak dan akhirnya gugur',
            'Bercak pada batang berwarna coklat gelap dan cekung',
            'Buah yang terinfeksi memiliki bercak hitam cekung di dekat tangkai'
        ],
        'solutions': [
            'Buang dan musnahkan daun yang terinfeksi segera',
            'Aplikasi fungisida berbasis Mancozeb atau Chlorothalonil',
            'Semprot fungisida Azoxystrobin atau Difenoconazole',
            'Lakukan penyemprotan setiap 7-10 hari terutama saat hujan',
            'Gunakan fungisida berbasis tembaga (Copper oxychloride)',
            'Tingkatkan sirkulasi udara dengan pemangkasan daun bawah',
            'Kurangi kelembaban dengan drainase yang baik',
            'Aplikasi pupuk berimbang untuk memperkuat tanaman'
        ],
        'prevention': [
            'Rotasi tanaman (jangan tanam tomat di lokasi sama selama 2-3 tahun)',
            'Gunakan mulsa plastik atau jerami untuk mencegah percikan tanah',
            'Hindari penyiraman dari atas (overhead watering)',
            'Beri jarak tanam yang cukup (60-90 cm)',
            'Pangkas daun bagian bawah untuk sirkulasi udara',
            'Gunakan varietas tahan penyakit',
            'Sterilisasi alat pertanian sebelum digunakan',
            'Bersihkan sisa tanaman setelah panen'
        ]
    },
    'Late Blight': {
        'name': 'Late Blight (Hawar Daun Akhir)',
        'symptoms': [
            'Bercak basah berwarna hijau gelap hingga hitam pada daun',
            'Bercak tidak beraturan dan menyebar sangat cepat',
            'Lapisan putih seperti tepung di bawah daun (spora jamur)',
            'Batang dan tangkai daun membusuk berwarna coklat kehitaman',
            'Buah memiliki bercak coklat keras dan membusuk',
            'Tanaman bisa mati dalam beberapa hari jika tidak ditangani'
        ],
        'solutions': [
            'SEGERA buang dan bakar tanaman yang terinfeksi parah',
            'Aplikasi fungisida sistemik: Metalaxyl atau Dimethomorph',
            'Gunakan fungisida kontak: Chlorothalonil atau Mancozeb',
            'Semprot fungisida protektif sebelum hujan',
            'Kombinasi fungisida sistemik + kontak untuk hasil maksimal',
            'Semprot setiap 5-7 hari saat cuaca lembab',
            'Tingkatkan drainase dan kurangi kelembaban',
            'Hindari bekerja di lahan saat tanaman basah'
        ],
        'prevention': [
            'Gunakan varietas tahan late blight',
            'Monitor cuaca: semprot preventif sebelum periode lembab/hujan',
            'Tanam di tempat dengan sirkulasi udara baik',
            'Hindari tanam terlalu rapat',
            'Jangan menanam tomat dekat kentang (inang utama)',
            'Gunakan mulsa dan hindari penyiraman dari atas',
            'Buang gulma dan sisa tanaman yang terinfeksi',
            'Lakukan sanitasi lahan secara menyeluruh'
        ]
    },
    'Leaf Miner': {
        'name': 'Leaf Miner (Lalat Pengorok Daun)',
        'symptoms': [
            'Garis-garis berkelok seperti terowongan pada permukaan daun',
            'Jalur korokan berwarna putih atau kecoklatan',
            'Lubang kecil tempat masuk/keluar larva dewasa',
            'Daun menjadi keriput dan pertumbuhan terhambat',
            'Serangan berat menyebabkan daun kering dan gugur',
            'Produktivitas tanaman menurun drastis'
        ],
        'solutions': [
            'Petik dan musnahkan daun yang terserang',
            'Aplikasi insektisida sistemik: Abamectin atau Cyromazine',
            'Semprot insektisida kontak: Profenofos atau Deltamethrin',
            'Gunakan perangkap kuning lengket untuk tangkap lalat dewasa',
            'Aplikasi pestisida nabati: ekstrak nimba (neem oil)',
            'Semprot pada pagi/sore hari, ulangi setiap 7 hari',
            'Lakukan rotasi insektisida untuk hindari resistensi',
            'Tingkatkan nutrisi tanaman dengan pupuk NPK'
        ],
        'prevention': [
            'Pasang jaring serangga (insect netting) pada greenhouse',
            'Gunakan mulsa plastik perak untuk mengusir lalat',
            'Tanam tanaman perangkap: marigold atau kemangi',
            'Rotasi tanaman dengan non-host (jagung, kacang)',
            'Bersihkan gulma yang jadi inang alternatif',
            'Lepas parasitoid alami (Diglyphus isaea)',
            'Monitor rutin dan tindak segera saat ada serangan awal',
            'Sanitasi lahan: buang sisa tanaman lama'
        ]
    },
    'Leaf Mold': {
        'name': 'Leaf Mold (Jamur Daun / Cladosporium)',
        'symptoms': [
            'Bercak kuning pucat di permukaan atas daun',
            'Lapisan jamur berwarna abu-abu kecoklatan di bawah daun',
            'Daun menggulung dan mengering',
            'Bercak menyebar dari daun bawah ke atas',
            'Defoliasi (gugur daun) pada serangan berat',
            'Produktivitas menurun akibat fotosintesis terganggu'
        ],
        'solutions': [
            'Buang dan musnahkan daun yang terinfeksi',
            'Aplikasi fungisida: Chlorothalonil atau Mancozeb',
            'Gunakan fungisida sistemik: Azoxystrobin atau Myclobutanil',
            'Semprot setiap 7-10 hari terutama saat kelembaban tinggi',
            'Tingkatkan ventilasi udara di greenhouse',
            'Kurangi kelembaban dengan mengatur penyiraman',
            'Pangkas daun bagian bawah untuk sirkulasi udara',
            'Hindari penyiraman pada malam hari'
        ],
        'prevention': [
            'Jaga kelembaban relatif di bawah 85% (ideal 60-70%)',
            'Gunakan ventilasi yang baik di greenhouse',
            'Beri jarak tanam yang cukup (tidak terlalu rapat)',
            'Hindari penyiraman dari atas (gunakan drip irrigation)',
            'Gunakan varietas tahan leaf mold',
            'Kontrol suhu: jangan terlalu dingin (ideal 21-27°C)',
            'Sanitasi: bersihkan gulma dan sisa tanaman',
            'Sterilisasi struktur greenhouse sebelum tanam'
        ]
    },
    'Mosaic Virus': {
        'name': 'Mosaic Virus (Virus Mosaik)',
        'symptoms': [
            'Pola belang hijau muda dan hijau tua pada daun (mosaic pattern)',
            'Daun mengkerut, menggulung, dan terdistorsi',
            'Pertumbuhan tanaman kerdil (stunting)',
            'Bunga rontok atau tidak terbentuk sempurna',
            'Buah berbintik-bintik dan berukuran kecil',
            'Produktivitas turun drastis hingga 20-50%'
        ],
        'solutions': [
            'TIDAK ADA obat untuk virus! Fokus pada pengendalian vektor',
            'Cabut dan musnahkan (bakar) tanaman yang terinfeksi SEGERA',
            'Kontrol serangga vektor: kutu daun (aphids) dan thrips',
            'Semprot insektisida untuk kutu daun: Imidacloprid atau Acetamiprid',
            'Gunakan minyak hortikultura atau sabun insektisida',
            'Semprot pestisida nabati: ekstrak bawang putih atau cabai',
            'Sterilisasi alat pertanian dengan alkohol 70% atau pemutih',
            'Cuci tangan sebelum menyentuh tanaman sehat'
        ],
        'prevention': [
            'Gunakan benih/bibit bersertifikat bebas virus',
            'Tanam varietas tahan virus mosaik',
            'Kontrol kutu daun dan thrips sejak awal',
            'Pasang mulsa reflektif (aluminium foil) untuk mengusir kutu daun',
            'Tanam tanaman perangkap atau refugia untuk musuh alami',
            'Hindari menyentuh tanaman tomat setelah merokok (TMV)',
            'Lakukan karantina tanaman baru sebelum ditanam',
            'Bersihkan gulma yang jadi inang virus',
            'Monitor rutin dan tindak cepat saat ada gejala'
        ]
    },
    'Septoria': {
        'name': 'Septoria Leaf Spot (Bercak Daun Septoria)',
        'symptoms': [
            'Bercak bulat kecil (2-3 mm) berwarna abu-abu dengan tepi coklat gelap',
            'Titik hitam kecil (pycnidia) di tengah bercak',
            'Bercak dimulai dari daun bawah dan menyebar ke atas',
            'Daun menguning, kering, dan gugur prematur',
            'Defoliasi berat menyebabkan buah terbakar matahari',
            'Produktivitas menurun hingga 50% pada serangan parah'
        ],
        'solutions': [
            'Buang dan musnahkan daun yang terinfeksi',
            'Aplikasi fungisida: Chlorothalonil, Mancozeb, atau Copper',
            'Gunakan fungisida sistemik: Azoxystrobin atau Pyraclostrobin',
            'Semprot setiap 7-14 hari tergantung cuaca',
            'Semprot pada pagi hari agar daun cepat kering',
            'Pangkas daun bagian bawah untuk sirkulasi udara',
            'Tingkatkan drainase dan kurangi kelembaban',
            'Gunakan mulsa untuk mencegah percikan tanah'
        ],
        'prevention': [
            'Rotasi tanaman minimal 2-3 tahun',
            'Gunakan mulsa plastik atau organik',
            'Hindari penyiraman dari atas (overhead watering)',
            'Beri jarak tanam yang cukup (60-90 cm)',
            'Pangkas daun bawah untuk ventilasi',
            'Gunakan varietas yang lebih tahan',
            'Bersihkan sisa tanaman setelah panen',
            'Sterilisasi alat pertanian',
            'Hindari bekerja saat tanaman basah'
        ]
    },
    'Spider Mites': {
        'name': 'Spider Mites (Tungau Laba-laba)',
        'symptoms': [
            'Bintik-bintik kuning atau putih kecil pada daun (stippling)',
            'Jaring laba-laba halus di bawah daun dan ujung tanaman',
            'Daun menguning, mengering, dan rontok',
            'Pertumbuhan tanaman terhambat dan kerdil',
            'Tungau sangat kecil (0.5 mm), terlihat seperti titik merah/hijau',
            'Serangan parah menyebabkan kematian tanaman'
        ],
        'solutions': [
            'Semprot air bertekanan tinggi untuk menghilangkan tungau',
            'Aplikasi acaricide (miticide): Abamectin atau Spiromesifen',
            'Gunakan insektisida nabati: minyak nimba (neem oil)',
            'Semprot sabun insektisida atau minyak hortikultura',
            'Aplikasi sulfur (belerang) sebagai acaricide alami',
            'Semprot pada pagi/sore hari, fokus di bawah daun',
            'Ulangi aplikasi setiap 5-7 hari (siklus hidup tungau)',
            'Tingkatkan kelembaban (tungau suka kondisi kering)'
        ],
        'prevention': [
            'Monitor rutin dengan kaca pembesar (tungau sangat kecil)',
            'Jaga kelembaban udara di atas 50% (tungau suka kering)',
            'Lepas predator alami: Phytoseiulus persimilis atau lacewings',
            'Tanam tanaman pendamping: bawang putih, kemangi',
            'Hindari penggunaan insektisida broad-spectrum (bunuh musuh alami)',
            'Bersihkan gulma yang jadi tempat berkembang tungau',
            'Karantina tanaman baru sebelum masuk greenhouse',
            'Semprot air secara berkala untuk jaga kelembaban',
            'Gunakan mulsa reflektif untuk mengusir tungau'
        ]
    },
    'Yellow Leaf Curl Virus': {
        'name': 'Yellow Leaf Curl Virus (TYLCV)',
        'symptoms': [
            'Daun menguning dimulai dari tepi daun',
            'Daun menggulung ke atas (cupping/curling)',
            'Pertumbuhan tanaman sangat kerdil (stunting)',
            'Ruas batang memendek (internodes shortened)',
            'Bunga rontok atau tidak terbentuk',
            'Buah sangat sedikit atau tidak ada sama sekali'
        ],
        'solutions': [
            'TIDAK ADA obat untuk virus! Fokus pada pengendalian vektor kutu kebul',
            'Cabut dan SEGERA musnahkan (bakar) tanaman yang terinfeksi',
            'Kontrol kutu kebul (whitefly): Imidacloprid, Thiamethoxam, Spiromesifen',
            'Gunakan insektisida kontak: Pymetrozine atau Buprofezin',
            'Semprot minyak hortikultura atau sabun insektisida',
            'Pasang perangkap kuning lengket di sekitar tanaman',
            'Aplikasi insektisida setiap 5-7 hari pada populasi awal',
            'Gunakan mulsa reflektif untuk mengusir kutu kebul'
        ],
        'prevention': [
            'Gunakan varietas tahan TYLCV (sangat penting!)',
            'Tanam bibit sehat dan bebas kutu kebul',
            'Pasang jaring anti serangga (mesh 50) di greenhouse',
            'Tanam di dalam greenhouse untuk kontrol lebih baik',
            'Lakukan tanam serempak dalam area luas',
            'Bersihkan gulma yang jadi inang virus dan kutu kebul',
            'Monitor kutu kebul dengan perangkap kuning',
            'Hindari tanam dekat tanaman cucurbit (mentimun, labu)',
            'Karantina dan inspeksi tanaman baru',
            'Sterilisasi alat dan greenhouse sebelum tanam'
        ]
    },
    'Healthy': {
        'name': 'Tomat Sehat',
        'symptoms': [
            'Daun hijau segar tanpa bercak atau perubahan warna',
            'Tidak ada garis korokan atau lubang pada daun',
            'Pertumbuhan normal dan seragam',
            'Batang kokoh dan tegak',
            'Bunga dan buah berkembang dengan baik'
        ],
        'solutions': [
            'Pertahankan kondisi tanaman yang optimal',
            'Lanjutkan pemupukan berimbang (NPK + Ca + Mg)',
            'Jaga kelembaban tanah stabil (tidak becek/kering)',
            'Monitor rutin untuk deteksi dini hama/penyakit',
            'Lakukan pemangkasan rutin untuk sirkulasi udara',
            'Berikan ajir/tiang penyangga untuk pertumbuhan optimal'
        ],
        'prevention': [
            'Rotasi tanaman setiap musim',
            'Gunakan mulsa untuk jaga kelembaban dan supresi gulma',
            'Aplikasi pupuk organik (kompos) secara teratur',
            'Pemangkasan tunas samping (prunning) untuk fokus energi ke buah',
            'Penyiraman teratur dengan sistem drip irrigation',
            'Sanitasi lahan: bersihkan sisa tanaman dan gulma',
            'Monitor kondisi tanaman minimal 2-3 kali seminggu',
            'Jaga pH tanah optimal (6.0-6.8)',
            'Aplikasi mikroorganisme menguntungkan (Trichoderma, Mycorrhiza)'
        ]
    }
}

@app.route('/')
def index():
    # Ambil data dari session jika ada (dari redirect setelah predict)
    uploaded_image = session.pop('uploaded_image', None)
    detected_image = session.pop('detected_image', None)
    detection_results = session.pop('detection_results', None)
    
    return render_template('index.html', 
                           uploaded_image=uploaded_image,
                           detected_image=detected_image,
                           detection_results=detection_results)

# === UPLOAD DAN DETEKSI GAMBAR ===
@app.route('/predict', methods=['POST'])
def predict():
    if 'file' not in request.files:
        return "Tidak ada file yang diupload", 400

    file = request.files['file']
    if file.filename == '':
        return "Nama file kosong", 400

    if file:
        # Hapus file lama di folder uploads (opsional, untuk hemat storage)
        cleanup_old_files()
        
        # Generate nama file unik dengan timestamp
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        file_extension = os.path.splitext(file.filename)[1]
        filename = f"{timestamp}{file_extension}"
        
        # Simpan file upload
        save_path = os.path.join(UPLOAD_FOLDER, filename)
        file.save(save_path)

        # Jalankan deteksi
        results = model(save_path)
        
        # Simpan hasil deteksi di static/
        detected_filename = f"detected_{filename}"
        detected_image_path = os.path.join(UPLOAD_FOLDER, detected_filename)
        results[0].save(filename=detected_image_path)

        # === AMBIL HASIL DETEKSI DAN SOLUSI ===
        detection_info = []
        unique_diseases = {}  # Dictionary untuk menyimpan penyakit unik
        
        # Ambil informasi deteksi dari hasil YOLO
        boxes = results[0].boxes
        if len(boxes) > 0:
            for box in boxes:
                # Ambil class name
                class_id = int(box.cls[0])
                class_name = results[0].names[class_id]
                confidence = float(box.conf[0])
                
                # Hanya simpan jika class_name belum ada (untuk menghindari duplikasi)
                if class_name not in unique_diseases:
                    # Ambil solusi dari database
                    if class_name in DISEASE_SOLUTIONS:
                        disease_info = DISEASE_SOLUTIONS[class_name].copy()
                        disease_info['confidence'] = f"{confidence * 100:.1f}%"
                        disease_info['class_name'] = class_name
                        disease_info['count'] = 1  # Hitung jumlah deteksi
                        unique_diseases[class_name] = disease_info
                    else:
                        # Jika class tidak ada di database, tampilkan info basic
                        unique_diseases[class_name] = {
                            'name': class_name.replace('_', ' ').title(),
                            'confidence': f"{confidence * 100:.1f}%",
                            'class_name': class_name,
                            'count': 1,
                            'symptoms': ['Informasi tidak tersedia'],
                            'solutions': ['Silakan konsultasikan dengan ahli pertanian'],
                            'prevention': ['Lakukan monitoring rutin']
                        }
                else:
                    # Jika sudah ada, update count dan ambil confidence tertinggi
                    unique_diseases[class_name]['count'] += 1
                    current_conf = float(unique_diseases[class_name]['confidence'].replace('%', ''))
                    new_conf = confidence * 100
                    if new_conf > current_conf:
                        unique_diseases[class_name]['confidence'] = f"{new_conf:.1f}%"
            
            # Konversi dictionary ke list
            detection_info = list(unique_diseases.values())
        else:
            # Tidak ada deteksi
            detection_info.append({
                'name': 'Tidak Terdeteksi',
                'confidence': '0%',
                'class_name': 'none',
                'count': 0,
                'symptoms': ['Tidak ada penyakit atau hama yang terdeteksi'],
                'solutions': ['Gambar mungkin tidak jelas atau tanaman dalam kondisi sehat'],
                'prevention': ['Pastikan foto tanaman jelas dan fokus']
            })

        # Simpan ke session (hanya untuk satu kali tampil)
        session['uploaded_image'] = filename
        session['detected_image'] = detected_filename
        session['detection_results'] = detection_info
        
        # Redirect ke halaman utama (ini akan membuat hasil tampil sekali saja)
        return redirect(url_for('index'))

# === CLEANUP OLD FILES (opsional) ===
def cleanup_old_files():
    """Hapus file yang lebih dari 1 jam untuk hemat storage"""
    try:
        current_time = datetime.now()
        for filename in os.listdir(UPLOAD_FOLDER):
            file_path = os.path.join(UPLOAD_FOLDER, filename)
            if os.path.isfile(file_path):
                file_modified = datetime.fromtimestamp(os.path.getmtime(file_path))
                # Hapus file lebih dari 1 jam (dalam detik: 3600)
                if (current_time - file_modified).total_seconds() > 3600:
                    os.remove(file_path)
    except Exception as e:
        print(f"Error cleanup: {e}")

# === LIVE CAMERA DETEKSI (TANPA SOLUSI) ===
def generate_frames():
    camera = cv2.VideoCapture(0)
    while True:
        success, frame = camera.read()
        if not success:
            break
        else:
            results = model.predict(source=frame, conf=0.5, save=False, verbose=False)
            annotated_frame = results[0].plot()
            ret, buffer = cv2.imencode('.jpg', annotated_frame)
            frame = buffer.tobytes()
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')

@app.route('/live')
def live():
    return Response(generate_frames(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

if __name__ == '__main__':
    app.run(debug=True)