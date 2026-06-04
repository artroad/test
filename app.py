import os
import streamlit as st
import pandas as pd
import plotly.graph_objects as go

st.set_page_config(
    page_title="홈앤쇼핑 일일 매출 현황",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
        .stApp { background-color: #F5F7FA; }
        .block-container { padding-top: 2rem; }
        .metric-card {
            background: #FFFFFF;
            border-radius: 12px;
            padding: 28px 20px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.07);
            text-align: center;
        }
        .metric-label {
            font-size: 13px;
            color: #888;
            margin-bottom: 10px;
            font-weight: 500;
            letter-spacing: 0.3px;
        }
        .metric-value {
            font-size: 26px;
            font-weight: 700;
            color: #1a1a2e;
        }
        .delta-positive { font-size: 24px; font-weight: 700; color: #2E6DA4; }
        .delta-negative { font-size: 24px; font-weight: 700; color: #C0392B; }
    </style>
    """,
    unsafe_allow_html=True,
)

_dir = os.path.dirname(os.path.abspath(__file__))
df = None
for fname in ("products_data.csv", "products_data_new.csv"):
    fpath = os.path.join(_dir, fname)
    if not os.path.exists(fpath):
        continue
    try:
        _df = pd.read_csv(fpath, encoding="utf-8-sig")
    except UnicodeDecodeError:
        _df = pd.read_csv(fpath, encoding="cp949")
    if any(c.startswith("202") for c in _df.columns):
        df = _df
        break

if df is None:
    st.error("날짜 컬럼이 포함된 CSV 파일을 찾을 수 없습니다.")
    st.stop()

date_cols = [c for c in df.columns if c.startswith("202")]
df["카테고리"] = df["협력사명"].str.replace("유통", "", regex=False)

daily_totals = df[date_cols].sum()
today_sales = int(daily_totals.iloc[-1])
yesterday_sales = int(daily_totals.iloc[-2])
growth_rate = (today_sales - yesterday_sales) / yesterday_sales * 100


def fmt_krw(v):
    return f"₩{v:,.0f}"


def fmt_rate(r):
    arrow = "▲" if r >= 0 else "▼"
    sign = "+" if r >= 0 else ""
    return f"{arrow} {sign}{r:.1f}%"


st.title("홈앤쇼핑 일일 매출 현황")
st.markdown("---")

c1, c2, c3 = st.columns(3)
delta_cls = "delta-positive" if growth_rate >= 0 else "delta-negative"

with c1:
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-label">오늘 매출</div>
            <div class="metric-value">{fmt_krw(today_sales)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

with c2:
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-label">어제 매출</div>
            <div class="metric-value">{fmt_krw(yesterday_sales)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

with c3:
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-label">어제 대비 증감률</div>
            <div class="{delta_cls}">{fmt_rate(growth_rate)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.markdown("<br>", unsafe_allow_html=True)

FONT = dict(family="Malgun Gothic, AppleGothic, sans-serif", size=13, color="#333")
col_line, col_pie = st.columns([6, 4])

with col_line:
    fig_line = go.Figure()
    fig_line.add_trace(
        go.Scatter(
            x=date_cols,
            y=daily_totals.values,
            mode="lines+markers",
            line=dict(color="#2E6DA4", width=2.5, shape="spline"),
            marker=dict(size=7, color="#2E6DA4", line=dict(width=1.5, color="white")),
            fill="tozeroy",
            fillcolor="rgba(46,109,164,0.08)",
            hovertemplate="<b>%{x}</b><br>매출: ₩%{y:,.0f}<extra></extra>",
        )
    )
    fig_line.update_layout(
        title=dict(text="일별 매출 추이", font=dict(size=16, color="#1a1a2e")),
        font=FONT,
        plot_bgcolor="#FAFBFC",
        paper_bgcolor="#FFFFFF",
        xaxis=dict(showgrid=False, tickangle=-30, tickfont=dict(size=11), linecolor="#E0E0E0"),
        yaxis=dict(gridcolor="#F0F0F0", tickformat=",.0f", tickprefix="₩", tickfont=dict(size=11)),
        margin=dict(l=20, r=20, t=50, b=50),
        height=380,
        hovermode="x unified",
        showlegend=False,
    )
    st.plotly_chart(fig_line, use_container_width=True)

with col_pie:
    cat_sales = (
        df.groupby("카테고리")[date_cols]
        .sum()
        .sum(axis=1)
        .reset_index()
        .rename(columns={0: "매출"})
        .sort_values("매출", ascending=False)
    )

    palette = ["#4E79A7", "#59A14F", "#EDC948", "#B07AA1", "#FF9DA7", "#9C755F", "#BAB0AC"]

    fig_pie = go.Figure(
        go.Pie(
            labels=cat_sales["카테고리"],
            values=cat_sales["매출"],
            hole=0.42,
            marker=dict(colors=palette, line=dict(color="white", width=2)),
            textinfo="label+percent",
            textfont=dict(size=12),
            hovertemplate="<b>%{label}</b><br>매출: ₩%{value:,.0f}<br>비중: %{percent}<extra></extra>",
        )
    )
    fig_pie.update_layout(
        title=dict(text="카테고리별 매출 비중 (14일 누적)", font=dict(size=16, color="#1a1a2e")),
        font=FONT,
        paper_bgcolor="#FFFFFF",
        margin=dict(l=10, r=10, t=50, b=10),
        height=380,
        showlegend=False,
    )
    st.plotly_chart(fig_pie, use_container_width=True)
