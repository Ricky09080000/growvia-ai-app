import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
from conversation_manager import ConversationManager
from collections import Counter
import json

# ===== 認証設定 =====
ADMIN_PASSWORD = "growvia2024"  # 本番環境では環境変数で管理

# ===== ページ設定 =====
st.set_page_config(
    page_title="Growvia 管理ダッシュボード",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ===== CSS =====
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@300;400;500;700&display=swap');
    
    * {
        font-family: 'Noto Sans JP', sans-serif;
    }
    
    .metric-card {
        background: linear-gradient(135deg, #ecfdf5 0%, #d1fae5 100%);
        padding: 1.5rem;
        border-radius: 12px;
        border: 2px solid #10b981;
        text-align: center;
    }
    
    .metric-value {
        font-size: 2.5rem;
        font-weight: 700;
        color: #059669;
    }
    
    .metric-label {
        font-size: 0.9rem;
        color: #6b7280;
        margin-top: 0.5rem;
    }
</style>
""", unsafe_allow_html=True)

# ===== 認証 =====
def check_password():
    """パスワード認証"""
    
    if "authenticated" not in st.session_state:
        st.session_state.authenticated = False
    
    if not st.session_state.authenticated:
        st.markdown("## 🔐 管理者ログイン")
        
        password = st.text_input("パスワードを入力してください", type="password")
        
        if st.button("ログイン"):
            if password == ADMIN_PASSWORD:
                st.session_state.authenticated = True
                st.rerun()
            else:
                st.error("❌ パスワードが間違っています")
        
        st.stop()

check_password()

# ===== データ読み込み =====
conv_manager = ConversationManager()

# ===== ヘッダー =====
st.markdown("""
<div style="background: linear-gradient(135deg, #10b981 0%, #34d399 100%); padding: 2rem; border-radius: 16px; margin-bottom: 2rem; text-align: center;">
    <h1 style="color: white; margin: 0;">📊 Growvia 管理ダッシュボード</h1>
    <p style="color: rgba(255,255,255,0.9); margin-top: 0.5rem;">利用状況を可視化・分析</p>
</div>
""", unsafe_allow_html=True)

# ===== サイドバー =====
st.sidebar.title("📋 フィルター")

# 期間選択
period = st.sidebar.selectbox(
    "期間",
    ["全期間", "今月", "先月", "直近7日間", "直近30日間", "カスタム"]
)

if period == "カスタム":
    start_date = st.sidebar.date_input("開始日")
    end_date = st.sidebar.date_input("終了日")
else:
    end_date = datetime.now()
    if period == "今月":
        start_date = datetime(end_date.year, end_date.month, 1)
    elif period == "先月":
        if end_date.month == 1:
            start_date = datetime(end_date.year - 1, 12, 1)
        else:
            start_date = datetime(end_date.year, end_date.month - 1, 1)
    elif period == "直近7日間":
        start_date = end_date - timedelta(days=7)
    elif period == "直近30日間":
        start_date = end_date - timedelta(days=30)
    else:  # 全期間
        start_date = datetime(2020, 1, 1)

st.sidebar.markdown("---")

if st.sidebar.button("🔄 データを再読み込み"):
    st.rerun()

if st.sidebar.button("🚪 ログアウト"):
    st.session_state.authenticated = False
    st.rerun()

# ===== データ取得 =====
@st.cache_data(ttl=60)
def load_data():
    """全データを読み込み"""
    stats = conv_manager.get_statistics()
    return stats

stats = load_data()

# 期間でフィルタリング
filtered_convs = conv_manager.get_conversations_by_date(
    start_date=start_date.isoformat(),
    end_date=end_date.isoformat()
)

# ===== KPI指標 =====
st.markdown("### 📈 主要指標")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-value">{len(filtered_convs)}</div>
        <div class="metric-label">総会話数</div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    unique_users = len(set([c.get('user_id', 'default') for c in filtered_convs]))
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-value">{unique_users}</div>
        <div class="metric-label">利用ユーザー数</div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    avg_per_user = len(filtered_convs) / unique_users if unique_users > 0 else 0
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-value">{avg_per_user:.1f}</div>
        <div class="metric-label">ユーザー平均利用回数</div>
    </div>
    """, unsafe_allow_html=True)

with col4:
    growth_rate = 0  # 今月と先月の比較（後で実装）
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-value">{stats['conversations_this_month']}</div>
        <div class="metric-label">今月の利用数</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("---")

# ===== モード別分析 =====
st.markdown("### 🎯 モード別利用状況")

col1, col2 = st.columns(2)

with col1:
    # 円グラフ
    mode_counts = Counter([c['mode'] for c in filtered_convs])
    
    if mode_counts:
        fig_pie = px.pie(
            values=list(mode_counts.values()),
            names=list(mode_counts.keys()),
            title="モード別利用割合",
            color_discrete_sequence=px.colors.sequential.Greens
        )
        st.plotly_chart(fig_pie, use_container_width=True)
    else:
        st.info("データがありません")

with col2:
    # 棒グラフ
    if mode_counts:
        fig_bar = px.bar(
            x=list(mode_counts.keys()),
            y=list(mode_counts.values()),
            title="モード別利用回数",
            labels={'x': 'モード', 'y': '利用回数'},
            color_discrete_sequence=['#10b981']
        )
        st.plotly_chart(fig_bar, use_container_width=True)

st.markdown("---")

# ===== 時系列分析 =====
st.markdown("### 📅 時系列推移")

# 日別集計
daily_counts = {}
for conv in filtered_convs:
    date = conv['timestamp'][:10]  # YYYY-MM-DD
    daily_counts[date] = daily_counts.get(date, 0) + 1

if daily_counts:
    df_daily = pd.DataFrame(list(daily_counts.items()), columns=['日付', '利用回数'])
    df_daily['日付'] = pd.to_datetime(df_daily['日付'])
    df_daily = df_daily.sort_values('日付')
    
    fig_line = px.line(
        df_daily,
        x='日付',
        y='利用回数',
        title='日別利用推移',
        markers=True
    )
    fig_line.update_traces(line_color='#10b981')
    st.plotly_chart(fig_line, use_container_width=True)
else:
    st.info("データがありません")

st.markdown("---")

# ===== キーワード分析 =====
st.markdown("### 🔍 よく使われるキーワード")

all_messages = " ".join([c['user_message'] for c in filtered_convs])
import re
keywords = re.findall(r'[ぁ-んァ-ヶー一-龠]{2,}', all_messages)
keyword_counts = Counter(keywords).most_common(20)

if keyword_counts:
    col1, col2 = st.columns(2)
    
    with col1:
        # ワードクラウド風の棒グラフ
        df_keywords = pd.DataFrame(keyword_counts, columns=['キーワード', '出現回数'])
        fig_keywords = px.bar(
            df_keywords,
            x='出現回数',
            y='キーワード',
            orientation='h',
            title='トップ20キーワード',
            color='出現回数',
            color_continuous_scale='Greens'
        )
        st.plotly_chart(fig_keywords, use_container_width=True)
    
    with col2:
        st.markdown("#### 📋 キーワードリスト")
        for i, (keyword, count) in enumerate(keyword_counts[:10], 1):
            st.write(f"{i}. **{keyword}** ({count}回)")

st.markdown("---")

# ===== 会話サンプル =====
st.markdown("### 💬 最近の会話サンプル")

recent_convs = sorted(filtered_convs, key=lambda x: x['timestamp'], reverse=True)[:10]

for i, conv in enumerate(recent_convs, 1):
    timestamp = datetime.fromisoformat(conv['timestamp'])
    
    with st.expander(f"{i}. {conv['mode']} - {timestamp.strftime('%Y/%m/%d %H:%M')}"):
        st.markdown(f"**質問:** {conv['user_message']}")
        st.markdown(f"**回答:** {conv['assistant_message'][:200]}...")

st.markdown("---")

# ===== エクスポート機能 =====
st.markdown("### 💾 データエクスポート")

col1, col2 = st.columns(2)

with col1:
    if st.button("📄 CSVダウンロード"):
        # DataFrameに変換
        df_export = pd.DataFrame(filtered_convs)
        csv = df_export.to_csv(index=False, encoding='utf-8-sig')
        
        st.download_button(
            label="📥 CSVファイルをダウンロード",
            data=csv,
            file_name=f"growvia_data_{datetime.now().strftime('%Y%m%d')}.csv",
            mime="text/csv"
        )

with col2:
    if st.button("📊 レポート（テキスト）"):
        report = conv_manager.generate_monthly_report()
        
        st.download_button(
            label="📥 レポートをダウンロード",
            data=report['summary'],
            file_name=f"growvia_report_{datetime.now().strftime('%Y%m%d')}.txt",
            mime="text/plain"
        )