import streamlit as st
import pandas as pd
import io
from datetime import datetime
import plotly.express as px
import plotly.graph_objects as go

# ── Page Config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Dashboard Daily Monitoring CIF Issue",
    page_icon="🏛️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── CSS ───────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [data-testid="stAppViewContainer"] {
    font-family: 'Inter', sans-serif;
    background: #0A1628 !important;
}
[data-testid="stAppViewContainer"] > .main { background: #0A1628; }
[data-testid="block-container"] { padding: 1rem 1.5rem 2rem 1.5rem; }

/* Sidebar */
[data-testid="stSidebar"] { background: #0D1F3C !important; border-right: 1px solid #1E3A5F; }
[data-testid="stSidebar"] * { color: #C8D8EE !important; font-size: 0.82rem; }
[data-testid="stSidebar"] h2, [data-testid="stSidebar"] h3 {
    color: #5BA3F5 !important; font-size: 0.72rem; letter-spacing: 0.12em;
    text-transform: uppercase; margin-bottom: 0.3rem;
}
[data-testid="stSidebar"] label { color: #8FB4DC !important; }
[data-testid="stSidebar"] .stFileUploader {
    background: #162B4A !important; border: 2px dashed #2E5F9A !important;
    border-radius: 8px; padding: 0.5rem;
}
[data-testid="stSidebar"] .stButton > button {
    background: #1B4080 !important; color: #E2EBF6 !important;
    border: none !important; border-radius: 6px; font-size: 0.78rem;
    padding: 0.35rem 0.7rem;
}
[data-testid="stSidebar"] hr { border-color: #1E3A5F !important; }
[data-testid="stSidebar"] .stCaption { color: #6B8EB5 !important; font-size: 0.68rem; }

/* Header */
.dash-header {
    background: linear-gradient(135deg, #1057C8 0%, #1976D2 50%, #0D47A1 100%);
    border-radius: 14px; padding: 1.2rem 2rem; margin-bottom: 1.2rem;
    display: flex; align-items: center; gap: 1rem;
    box-shadow: 0 4px 20px rgba(16,87,200,0.4);
}
.dash-header h1 { font-size: 2.2rem; font-weight: 800; color: white; margin: 0; }
.dash-header p  { font-size: 0.78rem; color: #A8D0FF; margin: 0.2rem 0 0 0; }
.dash-header .icon { font-size: 2.6rem; }

/* Metric cards */
.kpi-grid { display: flex; gap: 0.7rem; margin-bottom: 1rem; flex-wrap: wrap; }
.kpi-card {
    background: linear-gradient(135deg, #1057C8, #1565C0);
    border-radius: 12px; padding: 1rem 1rem; flex: 1; min-width: 110px;
    box-shadow: 0 2px 12px rgba(16,87,200,0.3); position: relative; overflow: hidden;
    display: flex; flex-direction: column; align-items: center; justify-content: center;
    text-align: center;
}
.kpi-card::after {
    content: ''; position: absolute; right: -10px; bottom: -10px;
    width: 60px; height: 60px; border-radius: 50%;
    background: rgba(255,255,255,0.07);
}
.kpi-card .kv  { font-size: 2rem; font-weight: 800; color: #FF9800; line-height: 1; }
.kpi-card .kl  { font-size: 0.65rem; color: #A8D0FF; text-transform: uppercase;
                 letter-spacing: 0.1em; margin-top: 0.25rem; }
.kpi-card .ki  { font-size: 1.5rem; margin-top: 0.5rem; line-height: 1; }

/* Section headers */
.sec-hdr {
    background: linear-gradient(135deg, #1057C8, #1565C0);
    border-radius: 10px; padding: 0.55rem 1rem; margin-bottom: 0.7rem;
    display: flex; align-items: center; gap: 0.5rem;
    font-size: 0.82rem; font-weight: 700; color: white; letter-spacing: 0.03em;
}

/* Chart card */
.chart-card {
    background: #0D1F3C; border: 1px solid #1A3560; border-radius: 12px;
    padding: 0.9rem; margin-bottom: 0.9rem;
    box-shadow: 0 2px 10px rgba(0,0,0,0.3);
}

/* Table wrapper */
.tbl-card {
    background: #0D1F3C; border: 1px solid #1A3560; border-radius: 12px;
    padding: 0.9rem; margin-top: 0.8rem;
}

/* Streamlit elements dark override */
[data-testid="stDataFrame"] { border-radius: 8px; }
.stTextInput input {
    background: #0D1F3C !important; color: #C8D8EE !important;
    border: 1px solid #1E3A5F !important; border-radius: 8px !important;
}
.stTextInput label { color: #8FB4DC !important; font-size: 0.8rem !important; }
[data-testid="stMetric"] { background: transparent; }
</style>
""", unsafe_allow_html=True)

# ── Kolom & Mapping ───────────────────────────────────────────────────────────
RAW_COLS = [
    "TanggalIssue","Kode","IssueName","BranchCode","BranchName",
    "CustomerName","CIFNumber","AccountNo","Status",
    "TanggalConfirm","TanggalRespond","TanggalSelesai",
    "Remarks","IssueCat","isFinding","CreatedBy","PIC"
]
DATE_COLS = ["TanggalIssue","TanggalConfirm","TanggalRespond","TanggalSelesai"]

ISSUE_MAP = {
    "Nasabah Individual Validasi No. Handphone":                         "Validasi No. Handphone Individual",
    "Rekening Anak - Validasi Account Relationship":                     "Validasi Account Relationship (Rek. Anak)",
    "Nasabah Individual Validasi Flag Fraud":                            "Validasi Flag Fraud Individual",
    "Nasabah Non Individual tidak di input nama pengurus (Pemegam saham)":"Non-Individual – Nama Pengurus Belum Diinput",
    "Nasabah Individual Validasi Kewarganegaraan (WNA/WNI)":             "Validasi Kewarganegaraan Individual (WNI/WNA)",
    "Nasabah Individual Validasi Kewarganegaraan Lap. Antasena":         "Validasi Kewarganegaraan Laporan Antasena",
    "Pengisian Jenis Suku Bunga":                                        "Pengisian Jenis Suku Bunga",
    "Pengisian Jenis Tabungan":                                          "Pengisian Jenis Tabungan",
    "Pengisian Sifat Tabungan":                                          "Pengisian Sifat Tabungan",
    "Pengisian KYC Rekening Tidak Lengkap":                              "KYC Rekening Tidak Lengkap",
    "Nasabah Individual Indikasi CIF Ganda":                             "Indikasi CIF Ganda (Individual)",
    "Nasabah Individual Validasi Kode Kota DATI II":                     "Validasi Kode Kota DATI II (Individual)",
    "Nasabah Individual Validasi Golongan Debitur":                      "Validasi Golongan Debitur",
    "Nasabah Individual Validasi Negara":                                "Validasi Negara (Individual)",
    "Nasabah Individual Validasi Field Golongan Pajak":                  "Validasi Golongan Pajak",
    "Nasabah Individual Validasi Tanggal Lahir":                         "Validasi Tanggal Lahir",
    "Nasabah Individual Validasi Pengisian Nama Ibu Kandung":            "Validasi Nama Ibu Kandung",
    "Nasabah Individual Validasi Kode Pos":                              "Validasi Kode Pos",
    "Nasabah Individual Validasi Field Kode Profesi":                    "Validasi Kode Profesi (Individual)",
    "Nasabah Non Individual Validasi Bidang Usaha":                      "Non-Individual – Validasi Bidang Usaha",
    "Nasabah Non Individual CIF Ganda":                                  "CIF Ganda (Non-Individual)",
    "Nasabah Individual Validasi Penginputan No. KTP Berdasarkan Gender":"Validasi No. KTP vs Gender (Individual)",
    "Nasabah Non Individual Validasi SK Menkeh":                         "Non-Individual – Validasi SK Menkeh",
    "Nasabah Non Individual Validasi Pengisian No Telp Kantor":          "Validasi No. Telepon Kantor (Non-Individual)",
    "Nasabah Non Individual Validasi Nomor SIUP":                        "Validasi Nomor SIUP",
    "Nasabah Individual No. Handphone Ganda":                            "No. Handphone Ganda (Individual)",
}

PLOTLY_PALETTE = ["#FF9800","#1E88E5","#7B1FA2","#E53935","#43A047","#F4511E","#00ACC1","#8E24AA"]
ORANGE = "#FF9800"
BLUE   = "#1E88E5"
PURPLE = "#7B1FA2"

# ── Helpers ───────────────────────────────────────────────────────────────────
@st.cache_data(show_spinner=False)
def parse_excel(b: bytes, name: str) -> pd.DataFrame:
    try:
        df = pd.read_excel(io.BytesIO(b))
    except Exception:
        df = pd.read_excel(io.BytesIO(b), engine="xlrd")
    df.columns = [str(c).strip() for c in df.columns]
    df["_src"] = name
    for c in DATE_COLS:
        if c in df.columns:
            df[c] = pd.to_datetime(df[c], errors="coerce")
    return df


def enrich(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    for c in RAW_COLS:
        if c not in df.columns:
            df[c] = None

    # Tanggal derived
    df["Tanggal"] = df["TanggalConfirm"].apply(
        lambda v: v.strftime("%Y-%m-%d") if pd.notna(v) else None)
    df["Day"]   = df["TanggalConfirm"].apply(lambda v: v.day   if pd.notna(v) else None)
    df["Month"] = df["TanggalConfirm"].apply(lambda v: v.month if pd.notna(v) else None)
    df["Year"]  = df["TanggalConfirm"].apply(lambda v: v.year  if pd.notna(v) else None)

    # Kategori Konfirmasi
    def kat_konfirmasi(r):
        v = r.get("Remarks","")
        return "Belum Terkonfirmasi" if (pd.isna(v) or str(v).strip()=="") else str(v)
    df["Kategori Konfirmasi"] = df.apply(kat_konfirmasi, axis=1)

    # Kategori2
    def kat2(r):
        o = r.get("IssueCat",""); s = str(r.get("Status","")).strip()
        if (pd.isna(o) or str(o).strip()=="") and s=="Assign":
            return "Belum Terkonfirmasi"
        if pd.isna(o) or str(o).strip()=="":
            return "External"
        return str(o)
    df["Kategori2"] = df.apply(kat2, axis=1)

    # Temuan2
    def temuan2(r):
        p = r.get("isFinding",""); s = str(r.get("Status","")).strip()
        if (pd.isna(p) or str(p).strip()=="") and s=="Assign":
            return "Belum Terkonfirmasi"
        if pd.isna(p) or str(p).strip()=="":
            return "Ya"
        if str(p).strip()=="1":
            return "Ya"
        if str(p).strip()=="0":
            return "No"
        return str(p)
    df["Temuan2"] = df.apply(temuan2, axis=1)

    # Issue2
    def issue2(r):
        v = str(r.get("IssueName","")).strip()
        return ISSUE_MAP.get(v, "-")
    df["Issue2"] = df.apply(issue2, axis=1)

    return df


def make_chart_layout(title="", height=300):
    return dict(
        title=dict(text=title, font=dict(color="#C8D8EE", size=13), x=0.01, xanchor="left"),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        height=height, margin=dict(l=10, r=10, t=35 if title else 10, b=40),
        font=dict(color="#8FB4DC", size=11),
        legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color="#C8D8EE", size=10)),
        xaxis=dict(gridcolor="#1A3560", linecolor="#1A3560", tickcolor="#1A3560"),
        yaxis=dict(gridcolor="#1A3560", linecolor="#1A3560", tickcolor="#1A3560"),
    )

# ── Session State ─────────────────────────────────────────────────────────────
if "files" not in st.session_state:
    st.session_state.files: dict = {}

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 📁 Upload File Excel")
    ups = st.file_uploader("Excel (.xlsx/.xls)", type=["xlsx","xls"],
                           accept_multiple_files=True, label_visibility="collapsed")
    if ups:
        for f in ups:
            if f.name not in st.session_state.files:
                try:
                    st.session_state.files[f.name] = enrich(parse_excel(f.read(), f.name))
                    st.success(f"✅ {f.name}")
                except Exception as e:
                    st.error(f"❌ {f.name}: {e}")

    if st.session_state.files:
        st.markdown("---")
        st.markdown("## 📂 File Aktif")
        to_rm = []
        for fn in list(st.session_state.files.keys()):
            c1,c2 = st.columns([5,1])
            c1.caption(fn)
            if c2.button("✕", key=f"rm_{fn}"): to_rm.append(fn)
        for fn in to_rm:
            del st.session_state.files[fn]; st.rerun()
        if st.button("🗑️ Hapus Semua", use_container_width=True):
            st.session_state.files={}; st.rerun()

    st.markdown("---")
    st.markdown("## 🔍 Filter")

# ── Build Data ────────────────────────────────────────────────────────────────
if not st.session_state.files:
    st.markdown("""
    <div class="dash-header">
      <span class="icon">🏛️</span>
      <div><h1>Dashboard Daily Monitoring CIF Issue</h1></div>
    </div>""", unsafe_allow_html=True)
    st.info("👈 Upload file Excel di sidebar untuk menampilkan dashboard.")
    st.stop()

df_all = pd.concat(list(st.session_state.files.values()), ignore_index=True)

# ── Sidebar Filters ───────────────────────────────────────────────────────────
def opts(col, df=df_all):
    return sorted(df[col].dropna().astype(str).unique().tolist()) if col in df.columns else []

with st.sidebar:
    sel_pic    = st.multiselect("PIC",       options=opts("PIC"),       placeholder="Semua PIC")
    sel_kat2   = st.multiselect("Kategori",  options=opts("Kategori2"), placeholder="Semua Kategori")
    sel_status = st.multiselect("Status",    options=opts("Status"),    placeholder="Semua Status")
    sel_branch = st.multiselect("Branch",    options=opts("BranchName"),placeholder="Semua Branch")
    sel_temuan = st.multiselect("Temuan",    options=opts("Temuan2"),   placeholder="Semua")

    st.markdown("**Bulan**")
    month_opts = sorted(df_all["Month"].dropna().astype(int).unique().tolist())
    sel_month  = st.multiselect("Bulan", options=[str(m) for m in month_opts],
                                placeholder="Semua Bulan", label_visibility="collapsed")

    st.markdown("**Tahun**")
    year_opts = sorted(df_all["Year"].dropna().astype(int).unique().tolist(), reverse=True)
    sel_year  = st.multiselect("Tahun", options=[str(y) for y in year_opts],
                               placeholder="Semua Tahun", label_visibility="collapsed")

    st.markdown("**Tanggal Issue**")
    dmin = df_all["TanggalIssue"].dropna().min()
    dmax = df_all["TanggalIssue"].dropna().max()
    if pd.notna(dmin) and pd.notna(dmax):
        d_from = st.date_input("Dari",   value=dmin.date(), min_value=dmin.date(), max_value=dmax.date())
        d_to   = st.date_input("Sampai", value=dmax.date(), min_value=dmin.date(), max_value=dmax.date())
    else:
        d_from = d_to = None

# ── Apply Filters ─────────────────────────────────────────────────────────────
df = df_all.copy()
if sel_pic:    df = df[df["PIC"].astype(str).isin(sel_pic)]
if sel_kat2:   df = df[df["Kategori2"].astype(str).isin(sel_kat2)]
if sel_status: df = df[df["Status"].astype(str).isin(sel_status)]
if sel_branch: df = df[df["BranchName"].astype(str).isin(sel_branch)]
if sel_temuan: df = df[df["Temuan2"].astype(str).isin(sel_temuan)]
if sel_month:  df = df[df["Month"].astype(str).isin(sel_month)]
if sel_year:   df = df[df["Year"].astype(str).isin(sel_year)]
if d_from and d_to:
    df = df[(df["TanggalIssue"] >= pd.Timestamp(d_from)) &
            (df["TanggalIssue"] <= pd.Timestamp(d_to))]

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="dash-header">
  <span class="icon">🏛️</span>
  <div><h1>Dashboard Daily Monitoring CIF Issue</h1></div>
</div>""", unsafe_allow_html=True)

# ── KPI Row ───────────────────────────────────────────────────────────────────
total_issue  = len(df)
total_cif    = df["CIFNumber"].nunique()
total_rek    = df["AccountNo"].nunique()
total_branch = df["BranchName"].nunique()

st.markdown(f"""
<div class="kpi-grid">
  <div class="kpi-card"><div class="kv">{total_issue:,}</div><div class="kl">Total Issue</div><div class="ki">📋</div></div>
  <div class="kpi-card"><div class="kv">{total_cif:,}</div><div class="kl">Total CIF</div><div class="ki">👤</div></div>
  <div class="kpi-card"><div class="kv">{total_rek:,}</div><div class="kl">Total Rekening</div><div class="ki">🏦</div></div>
  <div class="kpi-card"><div class="kv">{total_branch:,}</div><div class="kl">Total Cabang</div><div class="ki">🏢</div></div>
</div>
""", unsafe_allow_html=True)

# ── Row 1: Status Bar | Tren Issue | Kategori Pie ─────────────────────────────
c1, c2, c3 = st.columns([1.2, 2, 1])

with c1:
    st.markdown('<div class="sec-hdr">📊 Perbandingan Status Issue</div>', unsafe_allow_html=True)
    with st.container():
        status_cnt = df["Status"].value_counts().reset_index()
        status_cnt.columns = ["Status","Jumlah"]
        fig_status = px.bar(status_cnt, x="Status", y="Jumlah",
                            color_discrete_sequence=[ORANGE],
                            text="Jumlah")
        fig_status.update_traces(textposition="outside", textfont_color="#C8D8EE",
                                 marker_line_width=0)
        fig_status.update_layout(**make_chart_layout(height=280))
        st.plotly_chart(fig_status, use_container_width=True, config={"displayModeBar":False})

with c2:
    st.markdown('<div class="sec-hdr">📈 Tren Issue Harian</div>', unsafe_allow_html=True)
    tren = df.groupby("TanggalIssue").size().reset_index(name="Jumlah")
    tren = tren.sort_values("TanggalIssue")
    tren["TglStr"] = tren["TanggalIssue"].dt.strftime("%Y-%m-%d")
    fig_tren = go.Figure()
    fig_tren.add_trace(go.Scatter(
        x=tren["TglStr"], y=tren["Jumlah"],
        fill="tozeroy", fillcolor="rgba(255,152,0,0.2)",
        line=dict(color=ORANGE, width=2),
        mode="lines+markers+text",
        text=tren["Jumlah"], textposition="top center",
        textfont=dict(color="#C8D8EE", size=9),
        marker=dict(color=ORANGE, size=5),
    ))
    fig_tren.update_layout(**make_chart_layout(height=280))
    fig_tren.update_xaxes(tickangle=-45, tickfont=dict(size=8))
    st.plotly_chart(fig_tren, use_container_width=True, config={"displayModeBar":False})

with c3:
    st.markdown('<div class="sec-hdr">🍩 Kategori Issue</div>', unsafe_allow_html=True)
    kat_cnt = df["Kategori2"].value_counts().reset_index()
    kat_cnt.columns = ["Kategori","Jumlah"]
    fig_pie = px.pie(kat_cnt, names="Kategori", values="Jumlah",
                     color_discrete_sequence=[ORANGE, BLUE, PURPLE,"#E53935","#43A047"],
                     hole=0.4)
    fig_pie.update_traces(textposition="outside", textinfo="value",
                          textfont=dict(color="#C8D8EE", size=10))
    fig_pie.update_layout(**make_chart_layout(height=280))
    st.plotly_chart(fig_pie, use_container_width=True, config={"displayModeBar":False})

# ── Row 2: Issue Bar | Branch Bar | Temuan Pie ────────────────────────────────
c4, c5, c6 = st.columns([1.6, 1.6, 1])

with c4:
    st.markdown('<div class="sec-hdr">📋 Top 10 Keterangan Issue</div>', unsafe_allow_html=True)
    df_iss = df[df["Issue2"] != "-"]
    iss_cnt = df_iss["Issue2"].value_counts().head(10).reset_index()
    iss_cnt.columns = ["Issue","Jumlah"]
    iss_cnt = iss_cnt.sort_values("Jumlah")
    fig_iss = px.bar(iss_cnt, x="Jumlah", y="Issue", orientation="h",
                     color_discrete_sequence=[PURPLE], text="Jumlah")
    fig_iss.update_traces(textposition="outside", textfont_color="#C8D8EE",
                          marker_line_width=0)
    fig_iss.update_layout(**make_chart_layout(height=320))
    fig_iss.update_yaxes(tickfont=dict(size=9))
    st.plotly_chart(fig_iss, use_container_width=True, config={"displayModeBar":False})

with c5:
    st.markdown('<div class="sec-hdr">🏢 Jumlah Issue Per Cabang (Top 10)</div>', unsafe_allow_html=True)
    br_cnt = df.groupby("BranchCode").size().reset_index(name="Jumlah")
    br_cnt["BranchCode"] = br_cnt["BranchCode"].astype(str).str.strip()
    br_cnt = br_cnt.sort_values("Jumlah", ascending=False).head(10).sort_values("Jumlah")
    fig_br = go.Figure(go.Bar(
        x=br_cnt["Jumlah"],
        y=br_cnt["BranchCode"],
        orientation="h",
        text=br_cnt["Jumlah"],
        textposition="outside",
        textfont=dict(color="#C8D8EE", size=10),
        marker=dict(color=BLUE, line=dict(width=0)),
    ))
    fig_br.update_layout(**make_chart_layout(height=320))
    fig_br.update_yaxes(type="category", tickfont=dict(size=9), categoryorder="array",
                        categoryarray=br_cnt["BranchCode"].tolist())
    st.plotly_chart(fig_br, use_container_width=True, config={"displayModeBar":False})

with c6:
    st.markdown('<div class="sec-hdr">🔍 Total Issue Valid (Temuan)</div>', unsafe_allow_html=True)
    tem_cnt = df["Temuan2"].value_counts().reset_index()
    tem_cnt.columns = ["Temuan","Jumlah"]
    fig_tem = px.pie(tem_cnt, names="Temuan", values="Jumlah",
                     color_discrete_sequence=[ORANGE, BLUE, PURPLE,"#E53935"],
                     hole=0.4)
    fig_tem.update_traces(textposition="outside", textinfo="value",
                          textfont=dict(color="#C8D8EE", size=10))
    fig_tem.update_layout(**make_chart_layout(height=320))
    st.plotly_chart(fig_tem, use_container_width=True, config={"displayModeBar":False})

# ── Data Table ────────────────────────────────────────────────────────────────
st.markdown('<div class="sec-hdr">📄 Detail Data</div>', unsafe_allow_html=True)

search = st.text_input("🔎 Cari di seluruh kolom…",
    placeholder="Nama nasabah, CIF, kode, branch, PIC, kategori…")
if search:
    mask = df.apply(lambda col: col.astype(str).str.contains(search, case=False, na=False)).any(axis=1)
    df = df[mask]

# Kolom Excel asli + kolom tambahan hasil kalkulasi + file sumber
SHOW = [
    # Kolom Excel asli
    "TanggalIssue", "Kode", "IssueName", "BranchCode", "BranchName",
    "CustomerName", "CIFNumber", "AccountNo", "Status",
    "TanggalConfirm", "TanggalRespond", "TanggalSelesai",
    "Remarks", "IssueCat", "isFinding", "CreatedBy", "PIC",
    # Kolom tambahan kalkulasi
    "Tanggal", "Day", "Month", "Year",
    "Kategori Konfirmasi", "Kategori2", "Temuan2", "Issue2",
    # File sumber
    "_src",
]
show_cols = [c for c in SHOW if c in df.columns]
df_tbl = df[show_cols].copy()

for c in DATE_COLS:
    if c in df_tbl.columns:
        df_tbl[c] = df_tbl[c].apply(
            lambda v: v.strftime("%d-%m-%Y") if pd.notna(v) and hasattr(v,"strftime") else "")

st.dataframe(df_tbl, use_container_width=True, height=420, hide_index=True,
    column_config={
        # Kolom Excel asli
        "TanggalIssue":        st.column_config.TextColumn("Tgl Issue",           width="small"),
        "Kode":                st.column_config.TextColumn("Kode",                width="small"),
        "IssueName":           st.column_config.TextColumn("Issue Name",          width="large"),
        "BranchCode":          st.column_config.TextColumn("Branch Code",         width="small"),
        "BranchName":          st.column_config.TextColumn("Branch Name",         width="medium"),
        "CustomerName":        st.column_config.TextColumn("Customer Name",       width="medium"),
        "CIFNumber":           st.column_config.TextColumn("CIF Number",          width="small"),
        "AccountNo":           st.column_config.TextColumn("Account No",          width="medium"),
        "Status":              st.column_config.TextColumn("Status",              width="small"),
        "TanggalConfirm":      st.column_config.TextColumn("Tgl Confirm",         width="small"),
        "TanggalRespond":      st.column_config.TextColumn("Tgl Respond",         width="small"),
        "TanggalSelesai":      st.column_config.TextColumn("Tgl Selesai",         width="small"),
        "Remarks":             st.column_config.TextColumn("Remarks",             width="large"),
        "IssueCat":            st.column_config.TextColumn("Issue Cat",           width="medium"),
        "isFinding":           st.column_config.TextColumn("isFinding",           width="small"),
        "CreatedBy":           st.column_config.TextColumn("Created By",          width="small"),
        "PIC":                 st.column_config.TextColumn("PIC",                 width="small"),
        # Kolom tambahan
        "Tanggal":             st.column_config.TextColumn("Tanggal",             width="small"),
        "Day":                 st.column_config.NumberColumn("Day",               width="small"),
        "Month":               st.column_config.NumberColumn("Month",             width="small"),
        "Year":                st.column_config.NumberColumn("Year",              width="small"),
        "Kategori Konfirmasi": st.column_config.TextColumn("Kategori Konfirmasi", width="large"),
        "Kategori2":           st.column_config.TextColumn("Kategori2",           width="medium"),
        "Temuan2":             st.column_config.TextColumn("Temuan2",             width="small"),
        "Issue2":              st.column_config.TextColumn("Issue2",              width="large"),
        "_src":                st.column_config.TextColumn("📄 File Sumber",      width="medium"),
    })

# ── Download Buttons ───────────────────────────────────────────────────────────
st.markdown('<div class="sec-hdr">⬇️ Unduh</div>', unsafe_allow_html=True)

@st.cache_data
def to_xl_data(df):
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as w:
        df.to_excel(w, index=False, sheet_name="Data Monitoring")
    return buf.getvalue()

@st.cache_data
def to_xl_dashboard(df_raw):
    """Ekspor ringkasan dashboard: KPI + semua rekap chart ke sheet terpisah."""
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as w:
        # Sheet 1: Rekap Status
        status_df = df_raw["Status"].value_counts().reset_index()
        status_df.columns = ["Status", "Jumlah"]
        status_df.to_excel(w, index=False, sheet_name="Status Issue")

        # Sheet 2: Tren Harian
        tren_df = df_raw.groupby("TanggalIssue").size().reset_index(name="Jumlah")
        tren_df["TanggalIssue"] = tren_df["TanggalIssue"].apply(
            lambda v: v.strftime("%Y-%m-%d") if pd.notna(v) and hasattr(v,"strftime") else "")
        tren_df.to_excel(w, index=False, sheet_name="Tren Harian")

        # Sheet 3: Kategori
        kat_df = df_raw["Kategori2"].value_counts().reset_index()
        kat_df.columns = ["Kategori", "Jumlah"]
        kat_df.to_excel(w, index=False, sheet_name="Kategori Issue")

        # Sheet 4: Top 10 Issue
        iss_df = df_raw[df_raw["Issue2"] != "-"]["Issue2"].value_counts().head(10).reset_index()
        iss_df.columns = ["Issue", "Jumlah"]
        iss_df.to_excel(w, index=False, sheet_name="Top 10 Issue")

        # Sheet 5: Top 10 Cabang
        br_df = df_raw.groupby("BranchCode").size().reset_index(name="Jumlah")
        br_df["BranchCode"] = br_df["BranchCode"].astype(str)
        br_df = br_df.sort_values("Jumlah", ascending=False).head(10)
        br_df.to_excel(w, index=False, sheet_name="Top 10 Cabang")

        # Sheet 6: Temuan
        tem_df = df_raw["Temuan2"].value_counts().reset_index()
        tem_df.columns = ["Temuan", "Jumlah"]
        tem_df.to_excel(w, index=False, sheet_name="Temuan")

        # Sheet 7: KPI Summary
        kpi_df = pd.DataFrame({
            "Metrik": ["Total Issue","Total CIF","Total Rekening","Total Cabang"],
            "Nilai": [
                len(df_raw),
                df_raw["CIFNumber"].nunique(),
                df_raw["AccountNo"].nunique(),
                df_raw["BranchName"].nunique(),
            ]
        })
        kpi_df.to_excel(w, index=False, sheet_name="KPI Summary")
    return buf.getvalue()

dl1, dl2, _ = st.columns([1.4, 1.4, 3])

dl1.download_button(
    label="📊 Unduh Dashboard (Ringkasan)",
    data=to_xl_dashboard(df),
    file_name=f"dashboard_cif_{datetime.today().strftime('%Y%m%d')}.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    use_container_width=True,
    help="Unduh rekap chart dashboard: KPI, Status, Tren, Kategori, Cabang, Temuan — tanpa detail baris"
)

dl2.download_button(
    label="📋 Unduh Tabel Data",
    data=to_xl_data(df_tbl),
    file_name=f"tabel_monitoring_{datetime.today().strftime('%Y%m%d')}.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    use_container_width=True,
    help="Unduh seluruh baris data yang tampil di tabel (termasuk kolom tambahan)"
)

st.markdown("---")
st.caption(f"Dashboard CIF Issue · {datetime.now().strftime('%d %b %Y %H:%M')} · "
           f"{len(st.session_state.files)} file · {len(df_all):,} baris total")
