import streamlit as st
import pandas as pd

from database import DATABASE_ANALIT
from calculator import hitung_gravimetri
from statistik import hitung_statistik, hitung_error
from interpretation import buat_interpretasi


st.set_page_config(
    page_title="GraviCalc",
    page_icon="⚗️",
    layout="wide"
)

st.title("⚗️ GraviCalc")
st.subheader("Gravimetric Analysis Calculator")

st.write(
    "Aplikasi untuk membantu perhitungan kadar analit "
    "menggunakan metode analisis gravimetri."
)

st.divider()

# PILIH ANALIT
st.header("1. Identitas Analisis")

pilihan_analit = st.selectbox(
    "Pilih analit yang akan dianalisis",
    list(DATABASE_ANALIT.keys())
)

data_analit = DATABASE_ANALIT[pilihan_analit]

st.info(
    f"Analit: {data_analit['nama']} | "
    f"Bentuk endapan/hasil timbang: {data_analit['endapan']}"
)

# INPUT DATA
st.header("2. Input Data Analisis")

jumlah_ulangan = st.selectbox(
    "Jumlah ulangan",
    ["Duplo (2 ulangan)", "Triplo (3 ulangan)"]
)

jumlah = 2 if jumlah_ulangan.startswith("Duplo") else 3

massa_sampel = st.number_input(
    "Massa sampel (gram)",
    min_value=0.0001,
    value=0.5000,
    step=0.001,
    format="%.4f"
)

kadar_teoritis = st.number_input(
    "Kadar teoritis (%)",
    min_value=0.0001,
    value=10.0000,
    step=0.1,
    format="%.4f"
)

massa_endapan = []

for i in range(jumlah):
    massa = st.number_input(
        f"Massa endapan/hasil timbang ulangan {i+1} (gram)",
        min_value=0.0,
        value=0.1000,
        step=0.001,
        format="%.4f",
        key=f"massa_{i}"
    )

    massa_endapan.append(massa)

# PROSES PERHITUNGAN
st.header("3. Hasil Analisis")

if st.button("Hitung Hasil Analisis", type="primary"):

    try:
        hasil = []

        for i, massa in enumerate(massa_endapan):

            hasil_hitung = hitung_gravimetri(
                massa_sampel,
                massa,
                data_analit
            )

            hasil.append({
                "Ulangan": i + 1,
                "Massa Sampel (g)": massa_sampel,
                "Massa Endapan (g)": massa,
                "Faktor Gravimetri": hasil_hitung["faktor_gravimetri"],
                "Massa Analit (g)": hasil_hitung["massa_analit"],
                "Kadar Analit (%)": hasil_hitung["kadar"]
            })

        df = pd.DataFrame(hasil)

        statistik = hitung_statistik(
            df["Kadar Analit (%)"].tolist()
        )

        rata_rata = statistik["rata_rata"]
        sd = statistik["standar_deviasi"]

        error = hitung_error(
            rata_rata,
            kadar_teoritis
        )

        st.success("Perhitungan berhasil!")

        # TABEL HASIL
        st.subheader("Tabel Hasil Perhitungan")
        st.dataframe(df, use_container_width=True)

        # RINGKASAN
        st.subheader("4. Ringkasan Hasil")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Rata-rata Kadar",
            f"{rata_rata:.4f}%"
        )

        col2.metric(
            "Standar Deviasi",
            f"{sd:.4f}%"
        )

        col3.metric(
            "Persen Error",
            f"{error:.4f}%"
        )

        # GRAFIK
        st.subheader("5. Grafik Kadar Analit")

        st.bar_chart(
            df.set_index("Ulangan")["Kadar Analit (%)"]
        )

        # INTERPRETASI
        st.subheader("6. Interpretasi Hasil")

        teks = buat_interpretasi(
            data_analit["nama"],
            data_analit["endapan"],
            rata_rata,
            sd,
            kadar_teoritis,
            error
        )

        st.text(teks)

        # DOWNLOAD
        st.subheader("7. Unduh Hasil")

        csv = df.to_csv(index=False).encode("utf-8")

        st.download_button(
            label="Unduh Hasil dalam CSV",
            data=csv,
            file_name="hasil_analisis_gravimetri.csv",
            mime="text/csv"
        )

    except ValueError as e:
        st.error(str(e))

    except Exception as e:
        st.error(f"Terjadi kesalahan: {e}")


st.divider()

st.caption(
    "GraviCalc | Gravimetric Analysis Calculator"
)
