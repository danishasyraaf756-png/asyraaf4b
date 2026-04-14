import streamlit as st
import math
import matplotlib.pyplot as plt
import pandas as pd

# 1. TETAPAN HALAMAN
st.set_page_config(page_title="PUO Geomatics Pro", layout="wide")

# Link Logo PUO
LOGO_URL = "https://vectorseek.com/wp-content/uploads/2023/10/Politeknik-Ungku-Omar-Logo-Vector.svg-.png"

# 2. PENGURUSAN SESSION STATE
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
if 'step' not in st.session_state:
    st.session_state.step = 1
if 'bil_sisi' not in st.session_state:
    st.session_state.bil_sisi = 3

# 3. GAYA VISUAL (DARK THEME & CUSTOM CSS)
st.markdown("""
    <style>
    .stApp { background-color: #0e1117; color: #ffffff; }
    h1, h2, h3, h4, p, label { color: #ffffff !important; text-align: center; }
    
    /* Container Metrik */
    [data-testid="stMetric"] {
        background-color: #1e293b !important;
        border: 1px solid #334155;
        border-radius: 12px;
        padding: 15px 20px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.5);
    }
    [data-testid="stMetricLabel"] { color: #94a3b8 !important; }
    [data-testid="stMetricValue"] { color: #38bdf8 !important; font-weight: bold; }
    
    /* Butang Utama */
    .stButton>button { 
        width: 100%; border-radius: 8px; height: 3.5em; 
        background-color: #2563eb; color: white; font-weight: bold;
        border: none;
    }
    
    /* Butang Download */
    .stDownloadButton>button {
        background-color: #059669 !important;
        color: white !important;
        width: 100% !important;
        border-radius: 8px !important;
    }

    /* Centerkan Imej */
    .stImage { display: flex; justify-content: center; }
    </style>
    """, unsafe_allow_html=True)

# --- HALAMAN 1: LOGIN ---
def login_page():
    # Logo Kecil & Center (Ratio 1 : 0.25 : 1)
    col1, col2, col3 = st.columns([1, 0.25, 1])
    with col2:
        st.image(LOGO_URL, use_container_width=True)
    
    st.markdown("<h1>🔐 SISTEM GEOMATIK PUO</h1>", unsafe_allow_html=True)
    
    c1, c2, c3 = st.columns([1, 1.2, 1])
    with c2:
        with st.form("login_form"):
            u = st.text_input("ID Pengguna")
            p = st.text_input("Kata Laluan", type="password")
            if st.form_submit_button("LOG MASUK"):
                if u == "admin" and p == "puo123":
                    st.session_state.logged_in = True
                    st.session_state.step = 2
                    st.rerun()
                else: 
                    st.error("ID atau Kata Laluan Salah!")

# --- HALAMAN 2: TETAPAN BILANGAN ---
def ask_count_page():
    # Logo Kecil (Ratio 1 : 0.15 : 1)
    col1, col2, col3 = st.columns([1, 0.15, 1])
    with col2:
        st.image(LOGO_URL, use_container_width=True)

    st.markdown("<h1>📐 KONFIGURASI POLIGON</h1>", unsafe_allow_html=True)
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        bil = st.number_input("Bilangan Garisan / Sisi:", min_value=3, max_value=50, value=st.session_state.bil_sisi)
        if st.button("Mula Masukkan Data ➡️"):
            st.session_state.bil_sisi = bil
            st.session_state.step = 3
            st.rerun()

# --- HALAMAN 3: PENGIRAAN & LAPORAN ---
def calculation_page():
    # Logo Paling Kecil (Ratio 1 : 0.12 : 1)
    col1, col2, col3 = st.columns([1, 0.12, 1])
    with col2:
        st.image(LOGO_URL, use_container_width=True)
        
    st.markdown(f"<h1>🖥️ ANALISIS DATA ({st.session_state.bil_sisi} SISI)</h1>", unsafe_allow_html=True)
    
    bil_sisi = st.session_state.bil_sisi
    inputs = []
    h_col = st.columns([1, 1, 1, 1, 2])
    h_col[0].markdown("**Garisan**"); h_col[1].markdown("**D**")
    h_col[2].markdown("**M**"); h_col[3].markdown("**S**")
    h_col[4].markdown("**Jarak (m)**")

    for i in range(bil_sisi):
        c = st.columns([1, 1, 1, 1, 2])
        c[0].write(f"{i+1} ➔ {i+2 if i+1 < bil_sisi else 1}")
        d = c[1].number_input("", key=f"d_{i}", min_value=0, max_value=359, label_visibility="collapsed")
        m = c[2].number_input("", key=f"m_{i}", min_value=0, max_value=59, label_visibility="collapsed")
        s = c[3].number_input("", key=f"s_{i}", min_value=0, max_value=59, label_visibility="collapsed")
        j = c[4].number_input("", key=f"j_{i}", min_value=0.0, format="%.3f", label_visibility="collapsed")
        inputs.append({'d': d, 'm': m, 's': s, 'j': j})

    if st.button("JANA ANALISIS, LUAS & PLOT"):
        sum_lat, sum_dep, sum_dist = 0.0, 0.0, 0.0
        raw_results = []

        for i, data in enumerate(inputs):
            brg_dec = data['d'] + (data['m']/60) + (data['s']/3600)
            brg_rad = math.radians(brg_dec)
            lat, dep = data['j'] * math.cos(brg_rad), data['j'] * math.sin(brg_rad)
            sum_lat += lat; sum_dep += dep; sum_dist += data['j']
            raw_results.append({'lat': lat, 'dep': dep, 'dist': data['j'], 'brg': f"{data['d']}° {data['m']}' {data['s']}\""})

        tikaian = math.sqrt(sum_lat**2 + sum_dep**2)
        ketepatan = sum_dist / tikaian if tikaian > 0 else 0
        
        adj_x, adj_y = [0.0], [0.0]
        curr_x, curr_y = 0.0, 0.0
        table_data = []

        for i, rr in enumerate(raw_results):
            c_lat = -(sum_lat / sum_dist) * rr['dist'] if sum_dist > 0 else 0
            c_dep = -(sum_dep / sum_dist) * rr['dist'] if sum_dist > 0 else 0
            f_lat, f_dep = rr['lat'] + c_lat, rr['dep'] + c_dep
            curr_x += f_dep; curr_y += f_lat
            adj_x.append(curr_x); adj_y.append(curr_y)
            
            # Simbol ' untuk fix format tarikh di Excel
            table_data.append({
                "Garisan": f"'{i+1}-{i+2 if i+1 < bil_sisi else 1}", 
                "Bering": rr['brg'], 
                "Jarak (m)": f"{rr['dist']:.3f}", 
                "Latit Adj (m)": f"{f_lat:.3f}", 
                "Depat Adj (m)": f"{f_dep:.3f}"
            })

        area = 0.0
        for k in range(len(adj_x)-1):
            area += (adj_x[k] * adj_y[k+1]) - (adj_x[k+1] * adj_y[k])
        area = abs(area) / 2.0

        st.divider()
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Tikaian", f"{tikaian:.3f} m")
        m2.metric("Ketepatan", f"1:{int(ketepatan)}" if ketepatan > 0 else "N/A")
        m3.metric("Jum. Jarak", f"{sum_dist:.2f} m")
        m4.metric("Luas", f"{area:.2f} m²")

        df = pd.DataFrame(table_data)
        st.dataframe(df, use_container_width=True)
        
        csv_data = df.to_csv(index=False).encode('utf-8')
        st.download_button(label="📥 MUAT TURUN LAPORAN CSV", data=csv_data, file_name='Laporan_PUO.csv', mime='text/csv')

        st.markdown("### 🗺️ Visualisasi Poligon Terlaras")
        fig, ax = plt.subplots(figsize=(8, 6))
        fig.patch.set_facecolor('#0e1117'); ax.set_facecolor('#1e293b')
        ax.plot(adj_x, adj_y, color='#38bdf8', marker='o', linewidth=2)
        for idx, (px, py) in enumerate(zip(adj_x[:-1], adj_y[:-1])):
            ax.annotate(f" Stn {idx+1}", (px, py), color="white", fontweight='bold')
        ax.set_aspect('equal'); ax.tick_params(colors='white'); ax.grid(alpha=0.1)
        st.pyplot(fig)

    if st.button("⬅️ Kembali ke Tetapan"):
        st.session_state.step = 2; st.rerun()

# --- SISTEM NAVIGASI ---
if not st.session_state.logged_in: login_page()
elif st.session_state.step == 2: ask_count_page()
else: calculation_page()