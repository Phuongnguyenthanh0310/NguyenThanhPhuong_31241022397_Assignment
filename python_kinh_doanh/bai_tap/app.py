import pandas as pd
import streamlit as st

st.set_page_config(page_title="Supermarket Sales Dashboard", layout="wide")
st.title("Dashboard doanh thu — Supermarket Sales")

DATA_PATH = Path("../data/supermarket_sales.csv")
if not DATA_PATH.exists():
    DATA_PATH = Path("data/supermarket_sales.csv")

@st.cache_data
def load_data(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path)
    df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]
    if "date" in df.columns:
        df["date"] = pd.to_datetime(df["date"], errors="coerce")
        df["thang"] = df["date"].dt.to_period("M").astype(str)
    if "gross_income" not in df.columns and {"unit_price", "quantity", "cogs"}.issubset(df.columns):
        df["gross_income"] = df["unit_price"] * df["quantity"] - df["cogs"]
    return df

df = load_data(DATA_PATH)

col_city = "city" if "city" in df.columns else None
col_cat = "product_line" if "product_line" in df.columns else None
col_rev = "total" if "total" in df.columns else "gross_income"

c1, c2 = st.columns(2)
if col_city:
    cities = ["Tất cả"] + sorted(df[col_city].dropna().unique().tolist())
    sel_city = c1.selectbox("Thành phố", cities)
    if sel_city != "Tất cả":
        df = df[df[col_city] == sel_city]

if col_cat:
    cats = ["Tất cả"] + sorted(df[col_cat].dropna().unique().tolist())
    sel_cat = c2.selectbox("Nhóm hàng", cats)
    if sel_cat != "Tất cả":
        df = df[df[col_cat] == sel_cat]

tong_dt = df[col_rev].sum() if col_rev in df.columns else 0.0
tong_ln = df["gross_income"].sum() if "gross_income" in df.columns else 0.0
so_don = len(df)
rating_tb = df["rating"].mean() if "rating" in df.columns else 0.0

k1, k2, k3, k4 = st.columns(4)
k1.metric("Số hóa đơn", f"{so_don:,}")
k2.metric("Tổng doanh thu", f"{tong_dt:,.2f}")
k3.metric("Tổng lợi nhuận gộp", f"{tong_ln:,.2f}")
k4.metric("Rating trung bình", f"{rating_tb:.2f}")

if "thang" in df.columns and col_rev in df.columns:
    monthly = df.groupby("thang", as_index=False)[col_rev].sum().sort_values("thang")
    st.subheader("Doanh thu theo tháng")
    st.line_chart(monthly.set_index("thang")[col_rev])

st.subheader("Dữ liệu chi tiết")
st.dataframe(df.head(50), use_container_width=True)
