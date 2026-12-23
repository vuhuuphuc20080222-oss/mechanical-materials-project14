import io
import sqlite3
from pathlib import Path
from datetime import datetime

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

APP_DIR = Path(__file__).resolve().parent
DB_PATH = APP_DIR / "mechanical_materials.db"

st.set_page_config(
    page_title="MECHANICAL MATERIALS",
    page_icon="⚙️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Industrial visual system
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@500;600;700;800&family=IBM+Plex+Mono:wght@400;500;600&family=Roboto:wght@400;500;700&display=swap');
:root { --mm-bg:#101820; --mm-panel:#18232d; --mm-panel2:#202e39; --mm-line:#344653; --mm-text:#e7edf0; --mm-muted:#9eafb9; --mm-accent:#f2a900; --mm-green:#55b88a; }
.stApp { background:var(--mm-bg); color:var(--mm-text); }
[data-testid="stHeader"] { background:rgba(16,24,32,.92); }
[data-testid="stSidebar"] { background:#141f28; border-right:1px solid var(--mm-line); }
h1,h2,h3 { font-family:'Barlow Condensed',sans-serif !important; letter-spacing:.7px; text-transform:uppercase; }
h1 { color:#f2a900 !important; font-size:2.65rem !important; }
h2,h3 { color:#e7edf0 !important; }
p, label, span, div { font-family:'Roboto',sans-serif; }
code, [data-testid="stMetricValue"] { font-family:'IBM Plex Mono',monospace !important; }
[data-testid="stMetric"] { background:linear-gradient(145deg,#1c2a35,#17232c); border:1px solid #344653; border-left:4px solid #f2a900; padding:15px 17px; border-radius:5px; }
[data-testid="stMetricLabel"] { color:#9eafb9 !important; }
[data-testid="stMetricValue"] { color:#f2a900 !important; }
div.stButton > button, div.stDownloadButton > button, button[kind="primary"] {
  background:#f2a900; color:#101820; border:0; border-radius:3px;
  font-weight:700; letter-spacing:.4px; min-height:2.55rem;
}
div.stButton > button:hover, div.stDownloadButton > button:hover { background:#ffc233; color:#101820; border:0; }
div[data-baseweb="tab-list"] { gap:5px; border-bottom:1px solid #344653; }
button[data-baseweb="tab"] { background:#18232d; color:#9eafb9; border-radius:3px 3px 0 0; }
button[data-baseweb="tab"][aria-selected="true"] { color:#f2a900; border-bottom:3px solid #f2a900; }
[data-testid="stDataFrame"] { border:1px solid #344653; }
hr { border-color:#344653; }
.mm-kicker { color:#9eafb9; font-family:'IBM Plex Mono',monospace; font-size:.75rem; letter-spacing:2px; }
.mm-subtitle { color:#9eafb9; font-family:'IBM Plex Mono',monospace; font-size:.78rem; letter-spacing:1px; }
.mm-card { background:#18232d; border:1px solid #344653; border-top:3px solid #f2a900; padding:15px 18px; border-radius:4px; }
.mm-tag { color:#f2a900; font-family:'IBM Plex Mono',monospace; font-size:.72rem; }
</style>
""", unsafe_allow_html=True)

COLUMNS = ["id", "ten_mac_thep", "nhom_vat_lieu", "gioi_han_chay_mpa", "do_ben_keo_mpa", "do_cung"]
DISPLAY = {
    "id": "ID",
    "ten_mac_thep": "Mác vật liệu",
    "nhom_vat_lieu": "Nhóm vật liệu",
    "gioi_han_chay_mpa": "Giới hạn chảy (MPa)",
    "do_ben_keo_mpa": "Độ bền kéo (MPa)",
    "do_cung": "Độ cứng (HB)",
}
SAMPLE = [
    ("CT3", "Thep carbon thuong", 240, 380, 120),
    ("C20", "Thep carbon ket cau", 245, 410, 130),
    ("C35", "Thep carbon ket cau", 320, 540, 160),
    ("C45", "Thep carbon ket cau", 340, 600, 200),
    ("SUS304", "Thep khong gi", 205, 515, 150),
    ("SUS316", "Thep khong gi", 205, 515, 150),
    ("GX15-32", "Gang xam", None, 150, 190),
    ("GX21-40", "Gang xam", None, 210, 200),
    ("AL6061-T6", "Hop kim nhom", 275, 310, 95),
]

def connect():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("""
        CREATE TABLE IF NOT EXISTS mac_vat_lieu (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ten_mac_thep TEXT NOT NULL COLLATE NOCASE UNIQUE,
            nhom_vat_lieu TEXT NOT NULL,
            gioi_han_chay_mpa REAL NULL,
            do_ben_keo_mpa REAL NOT NULL CHECK(do_ben_keo_mpa > 0),
            do_cung REAL NOT NULL CHECK(do_cung > 0)
        )
    """)
    conn.commit()
    count = conn.execute("SELECT COUNT(*) FROM mac_vat_lieu").fetchone()[0]
    if count == 0:
        conn.executemany("""
            INSERT OR IGNORE INTO mac_vat_lieu
            (ten_mac_thep, nhom_vat_lieu, gioi_han_chay_mpa, do_ben_keo_mpa, do_cung)
            VALUES (?, ?, ?, ?, ?)
        """, SAMPLE)
        conn.commit()
    return conn

def fetch_all(conn):
    return pd.read_sql_query("SELECT * FROM mac_vat_lieu ORDER BY id", conn)

def validate(name, group, ys, uts, hardness):
    if not name.strip() or not group.strip():
        raise ValueError("Tên mác thép và nhóm vật liệu không được để trống.")
    if uts <= 0 or hardness <= 0:
        raise ValueError("Độ bền kéo và độ cứng phải lớn hơn 0.")
    if ys is not None and ys <= 0:
        raise ValueError("Giới hạn chảy phải lớn hơn 0 hoặc để trống.")
    if ys is not None and ys > uts:
        raise ValueError("Giới hạn chảy không được lớn hơn độ bền kéo.")

def add_record(conn, values):
    conn.execute("""
        INSERT INTO mac_vat_lieu
        (ten_mac_thep, nhom_vat_lieu, gioi_han_chay_mpa, do_ben_keo_mpa, do_cung)
        VALUES (?, ?, ?, ?, ?)
    """, values)
    conn.commit()

def update_record(conn, record_id, values):
    conn.execute("""
        UPDATE mac_vat_lieu SET ten_mac_thep=?, nhom_vat_lieu=?,
        gioi_han_chay_mpa=?, do_ben_keo_mpa=?, do_cung=? WHERE id=?
    """, (*values, record_id))
    conn.commit()

def delete_record(conn, record_id):
    conn.execute("DELETE FROM mac_vat_lieu WHERE id=?", (record_id,))
    conn.commit()

def make_excel(df):
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        df.rename(columns=DISPLAY).to_excel(writer, index=False, sheet_name="Mac vat lieu")
        ws = writer.sheets["Mac vat lieu"]
        ws.freeze_panes = "A2"
        ws.auto_filter.ref = ws.dimensions
        for col in ws.columns:
            width = min(max(len(str(c.value or "")) for c in col) + 3, 38)
            ws.column_dimensions[col[0].column_letter].width = width
    return buf.getvalue()

conn = connect()
df = fetch_all(conn)

# Sidebar navigation / system status
with st.sidebar:
    st.markdown("<div class='mm-kicker'>ENGINEERING DATABASE / 014</div>", unsafe_allow_html=True)
    st.markdown("## ⚙️ MECHANICAL<br>MATERIALS", unsafe_allow_html=True)
    st.markdown("<div class='mm-subtitle'>MATERIAL SPECIFICATION & DATA CONTROL</div>", unsafe_allow_html=True)
    st.divider()
    page = st.radio(
        "MODULE NAVIGATION",
        ["Tổng quan", "Tra cứu vật liệu", "Quản lý dữ liệu", "Phân tích cơ tính", "Xuất dữ liệu", "Thông tin hệ thống"],
        label_visibility="visible",
    )
    st.divider()
    st.markdown("**DATABASE STATUS**")
    st.success("LOCAL DATABASE / ONLINE: N/A")
    st.caption(f"SQLite · {DB_PATH.name}")
    st.caption(f"Last session: {datetime.now().strftime('%d/%m/%Y %H:%M')}")

st.markdown("<div class='mm-kicker'>ĐỀ TÀI 14 / CƠ SỞ DỮ LIỆU VẬT LIỆU CƠ KHÍ</div>", unsafe_allow_html=True)
st.title("MECHANICAL MATERIALS")
st.markdown("<div class='mm-subtitle'>TRA CỨU · QUẢN LÝ · PHÂN TÍCH THÔNG SỐ CƠ TÍNH</div>", unsafe_allow_html=True)
st.divider()

if page == "Tổng quan":
    st.subheader("SYSTEM OVERVIEW / TỔNG QUAN HỆ THỐNG")
    total = len(df)
    groups = df["nhom_vat_lieu"].nunique() if total else 0
    avg_uts = df["do_ben_keo_mpa"].mean() if total else 0
    max_uts = df["do_ben_keo_mpa"].max() if total else 0
    a,b,c,d = st.columns(4)
    a.metric("TỔNG MÁC VẬT LIỆU", f"{total:02d}", "records")
    b.metric("NHÓM VẬT LIỆU", f"{groups:02d}", "categories")
    c.metric("ĐỘ BỀN KÉO TRUNG BÌNH", f"{avg_uts:.1f}", "MPa")
    d.metric("ĐỘ BỀN KÉO CAO NHẤT", f"{max_uts:.1f}", "MPa")
    st.markdown("### MATERIAL REGISTER / DANH MỤC VẬT LIỆU")
    st.dataframe(df.rename(columns=DISPLAY), use_container_width=True, hide_index=True)
    left, right = st.columns([1.15, 1])
    with left:
        st.markdown("### PHÂN BỐ THEO NHÓM")
        group_counts = df["nhom_vat_lieu"].value_counts()
        fig, ax = plt.subplots(figsize=(7,3.8))
        fig.patch.set_facecolor("#18232d")
        ax.set_facecolor("#18232d")
        ax.barh(group_counts.index, group_counts.values, color="#f2a900")
        ax.tick_params(colors="#dce4e8")
        ax.set_xlabel("Số lượng mác", color="#dce4e8")
        ax.spines[["top","right","left"]].set_visible(False)
        ax.spines["bottom"].set_color("#536572")
        ax.grid(axis="x", alpha=.2)
        st.pyplot(fig, use_container_width=True)
        plt.close(fig)
    with right:
        st.markdown("### QUICK ACCESS / TRUY CẬP NHANH")
        st.markdown("<div class='mm-card'><div class='mm-tag'>MODULE 01</div><b>TRA CỨU VẬT LIỆU</b><br><small>Tìm kiếm theo mác, nhóm và khoảng cơ tính.</small><br><br><div class='mm-tag'>MODULE 02</div><b>QUẢN LÝ DỮ LIỆU</b><br><small>Thêm mới, cập nhật và xóa bản ghi.</small><br><br><div class='mm-tag'>MODULE 03</div><b>PHÂN TÍCH CƠ TÍNH</b><br><small>Biểu đồ so sánh và tương quan dữ liệu.</small></div>", unsafe_allow_html=True)

elif page == "Tra cứu vật liệu":
    st.subheader("MATERIAL SEARCH / TRA CỨU VẬT LIỆU")
    c1,c2 = st.columns([1.3,1])
    keyword = c1.text_input("TỪ KHÓA", placeholder="Nhập mác thép hoặc tên nhóm...")
    group_options = ["Tất cả"] + sorted(df["nhom_vat_lieu"].dropna().unique().tolist())
    group_choice = c2.selectbox("NHÓM VẬT LIỆU", group_options)
    st.markdown("#### PROPERTY FILTER / LỌC THEO CƠ TÍNH")
    p1,p2,p3,p4 = st.columns(4)
    uts_min = p1.number_input("Bền kéo min (MPa)", min_value=0.0, value=0.0, step=25.0)
    uts_max = p2.number_input("Bền kéo max (MPa, 0 = bỏ qua)", min_value=0.0, value=0.0, step=25.0)
    hb_min = p3.number_input("Độ cứng min (HB)", min_value=0.0, value=0.0, step=10.0)
    hb_max = p4.number_input("Độ cứng max (HB, 0 = bỏ qua)", min_value=0.0, value=0.0, step=10.0)
    result = df.copy()
    if keyword.strip():
        mask = result["ten_mac_thep"].str.contains(keyword, case=False, na=False) | result["nhom_vat_lieu"].str.contains(keyword, case=False, na=False)
        result = result[mask]
    if group_choice != "Tất cả":
        result = result[result["nhom_vat_lieu"] == group_choice]
    if uts_min: result = result[result["do_ben_keo_mpa"] >= uts_min]
    if uts_max: result = result[result["do_ben_keo_mpa"] <= uts_max]
    if hb_min: result = result[result["do_cung"] >= hb_min]
    if hb_max: result = result[result["do_cung"] <= hb_max]
    result = result.sort_values("do_ben_keo_mpa", ascending=False)
    st.metric("KẾT QUẢ PHÙ HỢP", len(result))
    st.dataframe(result.rename(columns=DISPLAY), use_container_width=True, hide_index=True)
    if not result.empty:
        selected_name = st.selectbox("XEM CHI TIẾT MÁC VẬT LIỆU", result["ten_mac_thep"].tolist())
        selected_row = result[result["ten_mac_thep"] == selected_name].iloc[0]
        x1,x2,x3 = st.columns(3)
        x1.metric("GIỚI HẠN CHẢY", "Chưa có dữ liệu" if pd.isna(selected_row["gioi_han_chay_mpa"]) else f'{selected_row["gioi_han_chay_mpa"]:g} MPa')
        x2.metric("ĐỘ BỀN KÉO", f'{selected_row["do_ben_keo_mpa"]:g} MPa')
        x3.metric("ĐỘ CỨNG", f'{selected_row["do_cung"]:g} HB')

elif page == "Quản lý dữ liệu":
    st.subheader("DATA MANAGEMENT / QUẢN LÝ DỮ LIỆU")
    add_tab, edit_tab, delete_tab = st.tabs(["➕ THÊM MỚI", "✏️ CẬP NHẬT", "🗑️ XÓA BẢN GHI"])
    with add_tab:
        st.markdown("#### NEW MATERIAL RECORD")
        with st.form("add_form", clear_on_submit=True):
            x1,x2 = st.columns(2)
            name = x1.text_input("MÁC VẬT LIỆU *")
            group = x2.text_input("NHÓM VẬT LIỆU *")
            x3,x4,x5 = st.columns(3)
            ys_blank = x3.checkbox("Chưa có giới hạn chảy")
            ys = None if ys_blank else x3.number_input("GIỚI HẠN CHẢY (MPa)", min_value=0.1, value=200.0)
            uts = x4.number_input("ĐỘ BỀN KÉO (MPa)", min_value=0.1, value=400.0)
            hb = x5.number_input("ĐỘ CỨNG (HB)", min_value=0.1, value=150.0)
            submit = st.form_submit_button("SAVE MATERIAL RECORD", type="primary")
            if submit:
                try:
                    validate(name, group, ys, uts, hb)
                    add_record(conn, (name.strip(), group.strip(), ys, uts, hb))
                    st.success(f"Đã thêm mác {name.strip()}.")
                    st.rerun()
                except sqlite3.IntegrityError:
                    st.error("Mác vật liệu đã tồn tại. Mỗi mác chỉ được xuất hiện một lần.")
                except Exception as e:
                    st.error(str(e))
    with edit_tab:
        if df.empty:
            st.info("Chưa có bản ghi.")
        else:
            selected_id = st.selectbox("CHỌN ID / MÁC VẬT LIỆU", df["id"].tolist(), format_func=lambda i: f"ID {i} — {df.loc[df.id == i, 'ten_mac_thep'].iloc[0]}")
            row = df[df["id"] == selected_id].iloc[0]
            with st.form("edit_form"):
                x1,x2 = st.columns(2)
                ename = x1.text_input("MÁC VẬT LIỆU", value=row["ten_mac_thep"])
                egroup = x2.text_input("NHÓM VẬT LIỆU", value=row["nhom_vat_lieu"])
                x3,x4,x5 = st.columns(3)
                ey_blank = x3.checkbox("Chưa có giới hạn chảy", value=pd.isna(row["gioi_han_chay_mpa"]), key="edit_y_blank")
                eys = None if ey_blank else x3.number_input("GIỚI HẠN CHẢY (MPa)", min_value=0.1, value=float(row["gioi_han_chay_mpa"]) if pd.notna(row["gioi_han_chay_mpa"]) else 200.0, key="edit_ys")
                euts = x4.number_input("ĐỘ BỀN KÉO (MPa)", min_value=0.1, value=float(row["do_ben_keo_mpa"]))
                ehb = x5.number_input("ĐỘ CỨNG (HB)", min_value=0.1, value=float(row["do_cung"]))
                save = st.form_submit_button("UPDATE RECORD", type="primary")
                if save:
                    try:
                        validate(ename, egroup, eys, euts, ehb)
                        update_record(conn, int(selected_id), (ename.strip(), egroup.strip(), eys, euts, ehb))
                        st.success("Đã cập nhật dữ liệu.")
                        st.rerun()
                    except sqlite3.IntegrityError:
                        st.error("Tên mác này đã được sử dụng bởi bản ghi khác.")
                    except Exception as e:
                        st.error(str(e))
    with delete_tab:
        if df.empty:
            st.info("Không có dữ liệu để xóa.")
        else:
            did = st.selectbox("CHỌN BẢN GHI CẦN XÓA", df["id"].tolist(), format_func=lambda i: f"ID {i} — {df.loc[df.id == i, 'ten_mac_thep'].iloc[0]}", key="delete_id")
            dname = df.loc[df.id == did, "ten_mac_thep"].iloc[0]
            st.warning(f"Bạn đang chuẩn bị xóa **{dname}**. Thao tác này không thể tự hoàn tác.")
            confirm = st.checkbox(f"Tôi xác nhận xóa {dname}.", key="confirm_delete")
            if st.button("DELETE SELECTED RECORD", disabled=not confirm, type="primary"):
                delete_record(conn, int(did))
                st.success(f"Đã xóa {dname}.")
                st.rerun()
    st.divider()
    st.markdown("#### CURRENT MATERIAL REGISTER")
    st.dataframe(df.rename(columns=DISPLAY), use_container_width=True, hide_index=True)

elif page == "Phân tích cơ tính":
    st.subheader("MECHANICAL PROPERTY ANALYSIS / PHÂN TÍCH CƠ TÍNH")
    if len(df) < 2:
        st.info("Cần ít nhất hai bản ghi để phân tích.")
    else:
        c1,c2 = st.columns(2)
        with c1:
            st.markdown("#### TENSILE STRENGTH vs HARDNESS")
            fig, ax = plt.subplots(figsize=(7,5))
            fig.patch.set_facecolor("#18232d"); ax.set_facecolor("#18232d")
            palette = ["#f2a900", "#55b88a", "#5ba6d0", "#df8063", "#a68ad4"]
            for i,(grp, part) in enumerate(df.groupby("nhom_vat_lieu")):
                ax.scatter(part["do_ben_keo_mpa"], part["do_cung"], s=85, label=grp, color=palette[i % len(palette)], edgecolors="#101820")
                for _, r in part.iterrows():
                    ax.annotate(r["ten_mac_thep"], (r["do_ben_keo_mpa"],r["do_cung"]), xytext=(5,5), textcoords="offset points", color="#e7edf0", fontsize=8)
            ax.set_xlabel("Độ bền kéo (MPa)", color="#e7edf0"); ax.set_ylabel("Độ cứng (HB)", color="#e7edf0")
            ax.tick_params(colors="#e7edf0"); ax.grid(alpha=.18); ax.legend(facecolor="#202e39", labelcolor="#e7edf0", fontsize=8)
            for s in ax.spines.values(): s.set_color("#536572")
            st.pyplot(fig, use_container_width=True); plt.close(fig)
        with c2:
            st.markdown("#### TENSILE STRENGTH RANKING")
            ranked = df.sort_values("do_ben_keo_mpa")
            fig, ax = plt.subplots(figsize=(7,5))
            fig.patch.set_facecolor("#18232d"); ax.set_facecolor("#18232d")
            ax.barh(ranked["ten_mac_thep"], ranked["do_ben_keo_mpa"], color="#f2a900")
            ax.set_xlabel("Độ bền kéo (MPa)", color="#e7edf0"); ax.tick_params(colors="#e7edf0")
            ax.grid(axis="x", alpha=.18)
            for s in ax.spines.values(): s.set_color("#536572")
            st.pyplot(fig, use_container_width=True); plt.close(fig)
        corr = df["do_ben_keo_mpa"].corr(df["do_cung"])
        st.metric("PEARSON CORRELATION COEFFICIENT (r)", f"{corr:.3f}" if pd.notna(corr) else "N/A")
        st.caption("Hệ số tương quan mô tả mức độ liên hệ tuyến tính trong tập dữ liệu; không chứng minh quan hệ nhân quả.")

elif page == "Xuất dữ liệu":
    st.subheader("DATA EXPORT / XUẤT DỮ LIỆU")
    st.write(f"Đang có **{len(df)}** bản ghi trong cơ sở dữ liệu.")
    st.download_button("⬇ EXPORT EXCEL (.XLSX)", make_excel(df), "mechanical_materials.xlsx",
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", type="primary")
    st.download_button("⬇ EXPORT CSV", df.to_csv(index=False, encoding="utf-8-sig").encode("utf-8-sig"),
        "mechanical_materials.csv", "text/csv")
    sql_backup = "\\n".join(conn.iterdump()).encode("utf-8")
    st.download_button("⬇ EXPORT SQL BACKUP", sql_backup,
        "mechanical_materials_backup.sql", "application/sql")
    st.info("Tệp Excel/CSV dùng để lưu trữ và trao đổi. Hãy sao lưu tệp cơ sở dữ liệu mechanical_materials.db để giữ toàn bộ dữ liệu local.")

elif page == "Thông tin hệ thống":
    st.subheader("SYSTEM INFORMATION / THÔNG TIN HỆ THỐNG")
    st.markdown("""
    **MECHANICAL MATERIALS — ĐỀ TÀI 14**

    Ứng dụng quản lý cơ sở dữ liệu mác vật liệu cơ khí, xây dựng bằng Python, Streamlit, SQLite, Pandas và Matplotlib.

    **Cấu trúc dữ liệu**
    - `id`: mã định danh tự tăng.
    - `ten_mac_thep`: tên mác vật liệu, không trùng lặp.
    - `nhom_vat_lieu`: nhóm vật liệu.
    - `gioi_han_chay_mpa`: giới hạn chảy, cho phép NULL.
    - `do_ben_keo_mpa`: độ bền kéo.
    - `do_cung`: độ cứng, đơn vị HB theo dữ liệu đề bài.

    **Các chức năng**
    - CN1: Xem tất cả vật liệu.
    - CN2: Tìm theo tên hoặc một phần tên.
    - CN3: Thêm vật liệu.
    - CN4: Cập nhật vật liệu.
    - CN5: Xóa vật liệu.
    - CN6: Lọc theo khoảng độ bền kéo và độ cứng.
    - CN7: Thống kê và trực quan hóa cơ tính.
    - CN8: Xuất dữ liệu Excel/CSV.

    **Lưu trữ:** SQLite local tại `mechanical_materials.db`, tự tạo khi chạy lần đầu.
    """)
    st.code(f"Database file: {DB_PATH}", language="text")
    st.warning("Các thông số mẫu được giữ đúng theo bộ SQL bạn cung cấp. Đây là dữ liệu phục vụ bài tập; cần kiểm chứng theo tiêu chuẩn và trạng thái vật liệu trước khi dùng cho thiết kế thực tế.")

st.divider()
st.markdown("<div class='mm-subtitle'>MECHANICAL MATERIALS · PROJECT 14 · LOCAL DEPLOYMENT</div>", unsafe_allow_html=True)
