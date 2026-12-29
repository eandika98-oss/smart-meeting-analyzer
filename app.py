
from flask import Flask, jsonify, request, render_template_string
from pymongo import MongoClient
from dotenv import load_dotenv
import os
import re

load_dotenv()

app = Flask(__name__)

# Koneksi MongoDB
MONGODB_URI = os.getenv("MONGODB_URI")

if not MONGODB_URI:
    raise ValueError("MONGODB_URI belum diatur!")

client = MongoClient(MONGODB_URI)
db = client["SmartMeetingAnalyzer"]
collection = db["hasil_rapat"]

HTML_DASHBOARD = '\n<!DOCTYPE html>\n<html>\n<head>\n    <meta charset="UTF-8">\n    <title>Smart Meeting Analyzer</title>\n\n    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>\n\n    <style>\n        body {\n            font-family: Arial, sans-serif;\n            background: #f1f5f9;\n            margin: 0;\n            padding: 25px;\n            color: #1e293b;\n        }\n\n        h1 { color: #1e3a8a; }\n\n        .cards {\n            display: grid;\n            grid-template-columns: repeat(4, 1fr);\n            gap: 15px;\n            margin: 25px 0;\n        }\n\n        .card {\n            background: white;\n            padding: 20px;\n            border-radius: 12px;\n            box-shadow: 0 2px 8px #0001;\n        }\n\n        .card h2 {\n            color: #2563eb;\n            font-size: 27px;\n        }\n\n        .panel {\n            background: white;\n            padding: 22px;\n            margin-bottom: 20px;\n            border-radius: 12px;\n            box-shadow: 0 2px 8px #0001;\n        }\n\n        input {\n            padding: 12px;\n            width: 65%;\n            border: 1px solid #cbd5e1;\n            border-radius: 6px;\n        }\n\n        button {\n            padding: 12px 18px;\n            background: #2563eb;\n            color: white;\n            border: none;\n            border-radius: 6px;\n            cursor: pointer;\n        }\n\n        .topic {\n            padding: 12px;\n            background: #eff6ff;\n            margin: 8px 0;\n            border-radius: 6px;\n        }\n\n        @media(max-width:700px) {\n            .cards {\n                grid-template-columns: repeat(2, 1fr);\n            }\n        }\n    </style>\n</head>\n\n<body>\n\n    <h1>Smart Meeting Analyzer</h1>\n    <p>Sistem Ringkasan dan Analisis Topik Rekaman Rapat</p>\n\n    <div class="cards">\n\n        <div class="card">\n            <p>Jumlah Bagian Audio</p>\n            <h2 id="bagian">-</h2>\n        </div>\n\n        <div class="card">\n            <p>Jumlah Kata Bersih</p>\n            <h2 id="kata">-</h2>\n        </div>\n\n        <div class="card">\n            <p>Word Error Rate</p>\n            <h2 id="wer">-</h2>\n        </div>\n\n        <div class="card">\n            <p>Jumlah Topik</p>\n            <h2 id="jumlahTopik">-</h2>\n        </div>\n\n    </div>\n\n    <div class="panel">\n        <h2>Ringkasan Rapat</h2>\n        <h3 id="judul">Memuat data...</h3>\n        <p id="ringkasan"></p>\n    </div>\n\n    <div class="panel">\n        <h2>Topik Pembahasan</h2>\n        <div id="topik"></div>\n    </div>\n\n    <div class="panel">\n        <h2>Grafik Topik Pembahasan</h2>\n        <canvas id="grafik"></canvas>\n    </div>\n\n    <div class="panel">\n        <h2>Pencarian Arsip Rapat</h2>\n\n        <input\n            type="text"\n            id="keyword"\n            placeholder="Masukkan kata kunci..."\n        >\n\n        <button onclick="cariRapat()">Cari</button>\n\n        <div id="hasilCari"></div>\n    </div>\n\n<script>\n\nasync function muatDashboard() {\n\n    try {\n        const response = await fetch("/api/hasil-rapat");\n        const data = await response.json();\n\n        if (!data.length) {\n            document.getElementById("judul").textContent =\n                "Belum ada data rapat";\n            return;\n        }\n\n        const rapat = data[0];\n\n        document.getElementById("bagian").textContent =\n            rapat.jumlah_bagian;\n\n        document.getElementById("kata").textContent =\n            rapat.jumlah_kata_transkrip_bersih.toLocaleString("id-ID");\n\n        document.getElementById("wer").textContent =\n            (rapat.wer * 100).toFixed(2) + "%";\n\n        document.getElementById("judul").textContent =\n            rapat.judul;\n\n        document.getElementById("ringkasan").textContent =\n            rapat.ringkasan;\n\n        const topik = rapat.hasil_topik || [];\n\n        document.getElementById("jumlahTopik").textContent =\n            topik.length;\n\n        document.getElementById("topik").innerHTML =\n            topik.map(t => `\n                <div class="topic">\n                    <strong>${t.topik}</strong><br>\n                    Kata kunci: ${t.kata_kunci.join(", ")}\n                </div>\n            `).join("");\n\n        // Grafik jumlah topik berdasarkan data LDA\n        const labels = ["Hakim Konstitusi", "Ekonomi dan Pembangunan", "RUU dan Agenda DPR", "Anggaran Negara", "Fraksi dan Laporan Anggaran"];\n        const values = [0.2784738559095633, 0.2468009760264829, 0.1884842808729384, 0.14400817631624327, 0.14223271087477218];\n\n        if (labels.length && values.length) {\n            new Chart(document.getElementById("grafik"), {\n                type: "bar",\n                data: {\n                    labels: labels,\n                    datasets: [{\n                        label: "Bobot Topik LDA",\n                        data: values\n                    }]\n                },\n                options: {\n                    responsive: true,\n                    indexAxis: "y"\n                }\n            });\n        } else {\n            document.getElementById("grafik").insertAdjacentHTML(\n                "afterend",\n                "<p>Data bobot LDA belum tersedia.</p>"\n            );\n        }\n\n    } catch (error) {\n        document.getElementById("judul").textContent =\n            "Gagal memuat data: " + error;\n    }\n}\n\n\nasync function cariRapat() {\n\n    const kata = document.getElementById("keyword").value.trim();\n\n    if (!kata) {\n        alert("Masukkan kata kunci terlebih dahulu!");\n        return;\n    }\n\n    const hasil = document.getElementById("hasilCari");\n\n    hasil.innerHTML = "Sedang mencari...";\n\n    try {\n        const response = await fetch(\n            "/api/pencarian?q=" + encodeURIComponent(kata)\n        );\n\n        const data = await response.json();\n\n        if (!response.ok) {\n            throw new Error(data.message);\n        }\n\n        if (data.jumlah_hasil === 0) {\n            hasil.innerHTML = "<p>Data tidak ditemukan.</p>";\n            return;\n        }\n\n        hasil.innerHTML = data.data.map(item => `\n            <div class="topic">\n                <h3>${item.judul}</h3>\n                <p>Sumber: ${item.sumber}</p>\n                <p>${item.ringkasan}</p>\n            </div>\n        `).join("");\n\n    } catch (error) {\n        hasil.innerHTML = "Terjadi kesalahan: " + error;\n    }\n}\n\nmuatDashboard();\n\n</script>\n\n</body>\n</html>\n'

# Dashboard
HTML_DASHBOARD = {dashboard_html}

@app.route("/")
def dashboard():
    return render_template_string(HTML_DASHBOARD)

@app.route("/api/hasil-rapat", methods=["GET"])
def hasil_rapat():
    data = list(collection.find())

    for item in data:
        item["_id"] = str(item["_id"])

    return jsonify(data)

@app.route("/api/pencarian", methods=["GET"])
def pencarian():
    kata = request.args.get("q", "").strip()

    if not kata:
        return jsonify({
            "status": "error",
            "message": "Masukkan kata kunci"
        }), 400

    pola = re.escape(kata)

    data = list(collection.find({
        "$or": [
            {"judul": {"$regex": pola, "$options": "i"}},
            {"ringkasan": {"$regex": pola, "$options": "i"}},
            {"transkrip": {"$regex": pola, "$options": "i"}},
            {"teks_bersih": {"$regex": pola, "$options": "i"}}
        ]
    }))

    hasil = []

    for item in data:
        hasil.append({
            "id": str(item["_id"]),
            "judul": item.get("judul", ""),
            "ringkasan": item.get("ringkasan", ""),
            "sumber": item.get("sumber", "")
        })

    return jsonify({
        "status": "success",
        "jumlah_hasil": len(hasil),
        "data": hasil
    })

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001, debug=False)
