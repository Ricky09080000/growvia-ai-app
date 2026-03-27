import streamlit as st
from utils import get_answer, get_consultation, get_outing_plan
from conversation_manager import ConversationManager
from datetime import datetime

# ===== 会話管理システムの初期化 =====
conv_manager = ConversationManager()

# ===== ページ設定 =====
st.set_page_config(
    page_title="Growvia AIアシスタント",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ===== プレミアムデザインCSS =====
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@300;400;500;700&display=swap');
    
    * {
        font-family: 'Noto Sans JP', sans-serif;
    }
    
    /* ===== グローバル設定 ===== */
    .stApp {
        background: linear-gradient(135deg, #e8f5e9 0%, #fff3e0 50%, #fce4ec 100%);
        background-attachment: fixed;
    }
    
    /* ===== ヘッダー（緑一色版） ===== */
    .premium-header {
        background: #10b981;
        position: relative;
        padding: 3rem 2rem;
        border-radius: 24px;
        text-align: center;
        margin-bottom: 2.5rem;
        box-shadow: 0 8px 32px rgba(16, 185, 129, 0.4);
        overflow: hidden;
    }
    
    .premium-header::before {
        content: '';
        position: absolute;
        top: -50%;
        left: -50%;
        width: 200%;
        height: 200%;
        background: linear-gradient(
            45deg,
            transparent 30%,
            rgba(255, 255, 255, 0.1) 50%,
            transparent 70%
        );
        animation: shimmer 3s infinite;
    }
    
    @keyframes shimmer {
        0% { transform: translateX(-100%) translateY(-100%) rotate(45deg); }
        100% { transform: translateX(100%) translateY(100%) rotate(45deg); }
    }
    
    .premium-header h1 {
        color: white !important;
        -webkit-text-fill-color: white !important;
        text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.2);
        font-size: 2.8rem;
        font-weight: 700;
        margin: 0;
        letter-spacing: 0.02em;
        position: relative;
        z-index: 1;
    }
    
    .premium-header p {
        color: rgba(255, 255, 255, 0.95) !important;
        text-shadow: 1px 1px 2px rgba(0, 0, 0, 0.1);
        font-size: 1.15rem;
        margin-top: 1rem;
        font-weight: 400;
        letter-spacing: 0.05em;
        position: relative;
        z-index: 1;
    }
    
    /* ===== サイドバー ===== */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, 
            rgba(236, 253, 245, 0.95) 0%, 
            rgba(255, 255, 255, 0.95) 100%
        );
        backdrop-filter: blur(10px);
        border-right: 1px solid rgba(16, 185, 129, 0.1);
    }
    
    section[data-testid="stSidebar"] > div {
        padding-top: 2rem;
    }
    
    /* ===== モード選択 ===== */
    .stRadio > label {
        font-weight: 600;
        font-size: 1.1rem;
        color: #1f2937;
        margin-bottom: 1rem;
    }
    
    .stRadio > div {
        gap: 0.75rem;
    }
    
    .stRadio > div > label {
        background: white;
        padding: 1rem 1.25rem;
        border-radius: 12px;
        border: 2px solid transparent;
        cursor: pointer;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
        font-weight: 500;
    }
    
    .stRadio > div > label:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 16px rgba(16, 185, 129, 0.15);
        border-color: rgba(16, 185, 129, 0.3);
    }
    
    .stRadio > div > label[data-checked="true"] {
        background: linear-gradient(135deg, #ecfdf5 0%, #d1fae5 100%);
        border-color: #10b981;
        box-shadow: 0 4px 12px rgba(16, 185, 129, 0.2);
    }
    
    /* ===== 情報カード ===== */
    .stAlert {
        background: rgba(255, 255, 255, 0.9);
        backdrop-filter: blur(10px);
        border: 1px solid rgba(16, 185, 129, 0.2);
        border-radius: 16px;
        padding: 1.5rem;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
    }
    
    /* ===== 入力フォーム ===== */
    .stNumberInput > div > div > input,
    .stSelectbox > div > div > div {
        background: white;
        border: 2px solid #e5e7eb;
        border-radius: 12px;
        padding: 0.75rem 1rem;
        font-size: 1rem;
        transition: all 0.3s ease;
    }
    
    .stNumberInput > div > div > input:focus,
    .stSelectbox > div > div > div:focus {
        border-color: #10b981;
        box-shadow: 0 0 0 3px rgba(16, 185, 129, 0.1);
    }
    
    /* ===== チャットメッセージ ===== */
    .stChatMessage {
        background: rgba(255, 255, 255, 0.95);
        backdrop-filter: blur(10px);
        border-radius: 20px;
        padding: 1.5rem;
        margin: 1rem 0;
        border: 1px solid rgba(255, 255, 255, 0.3);
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.06);
        animation: messageSlideIn 0.4s cubic-bezier(0.4, 0, 0.2, 1);
    }
    
    @keyframes messageSlideIn {
        from {
            opacity: 0;
            transform: translateY(20px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    /* ユーザーメッセージ */
    .stChatMessage[data-testid="user-message"] {
        background: linear-gradient(135deg, #ecfdf5 0%, #d1fae5 100%);
        border-left: 4px solid #10b981;
    }
    
    /* アシスタントメッセージ */
    .stChatMessage[data-testid="assistant-message"] {
        background: linear-gradient(135deg, #fff7ed 0%, #fed7aa 100%);
        border-left: 4px solid #f59e0b;
    }
    
    /* ===== チャット入力エリア ===== */
    .stChatInputContainer {
        background: rgba(255, 255, 255, 0.95);
        backdrop-filter: blur(10px);
        border-top: 2px solid rgba(16, 185, 129, 0.2);
        padding: 1.5rem 0;
        box-shadow: 0 -4px 12px rgba(0, 0, 0, 0.05);
    }
    
    .stChatInput > div {
        border-radius: 16px;
        border: 2px solid #e5e7eb;
        transition: all 0.3s ease;
    }
    
    .stChatInput > div:focus-within {
        border-color: #10b981;
        box-shadow: 0 0 0 3px rgba(16, 185, 129, 0.1);
    }
    
    /* ===== ボタン ===== */
    .stButton > button {
        background: linear-gradient(135deg, #10b981 0%, #059669 100%);
        color: white;
        border: none;
        border-radius: 12px;
        padding: 0.75rem 1.5rem;
        font-weight: 600;
        font-size: 1rem;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        box-shadow: 0 4px 12px rgba(16, 185, 129, 0.3);
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 20px rgba(16, 185, 129, 0.4);
    }
    
    .stButton > button:active {
        transform: translateY(0);
    }
    
    /* ===== エクスパンダー ===== */
    .streamlit-expanderHeader {
        background: rgba(255, 255, 255, 0.9);
        border-radius: 12px;
        font-weight: 600;
    }
    
    /* ===== スピナー ===== */
    .stSpinner > div {
        border-color: #10b981 transparent transparent transparent !important;
    }
    
    /* ===== スクロールバー ===== */
    ::-webkit-scrollbar {
        width: 10px;
        height: 10px;
    }
    
    ::-webkit-scrollbar-track {
        background: rgba(229, 231, 235, 0.5);
        border-radius: 10px;
    }
    
    ::-webkit-scrollbar-thumb {
        background: linear-gradient(135deg, #10b981 0%, #059669 100%);
        border-radius: 10px;
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: linear-gradient(135deg, #059669 0%, #047857 100%);
    }
</style>
""", unsafe_allow_html=True)

# ===== ヘッダー =====
st.markdown("""
<div class="premium-header">
    <h1>🌿 Growvia AIアシスタント</h1>
    <p>お子さまの「非認知能力」を育む、あなたのパートナー</p>
</div>
""", unsafe_allow_html=True)

# ===== サイドバー：ロゴ表示 =====
st.sidebar.markdown("""
<div style="text-align: center; padding: 1.5rem 1rem; background: linear-gradient(135deg, #10b981, #34d399); border-radius: 16px; margin-bottom: 1rem; box-shadow: 0 4px 12px rgba(16, 185, 129, 0.3);">
    <h1 style="color: white; margin: 0; font-size: 2rem; font-weight: 700;">🌿 Growvia</h1>
    <p style="color: rgba(255,255,255,0.95); margin: 0.5rem 0 0 0; font-size: 0.95rem; font-weight: 500;">体験型教育のパイオニア</p>
</div>
""", unsafe_allow_html=True)
st.sidebar.markdown("---")

# ===== サイドバー：統計情報 =====
stats = conv_manager.get_statistics()
if stats['total_conversations'] > 0:
    st.sidebar.success(f"""
    **📊 ご利用状況**
    
    累計相談回数: **{stats['total_conversations']}回**
    
    今月の相談: **{stats['conversations_this_month']}回**
    """)

# ===== サイドバー：モード選択 =====
st.sidebar.title("🎯 モード選択")

mode = st.sidebar.radio(
    "利用したい機能を選んでください",
    ["🌿 お問い合わせ", "💭 子育て相談", "🗺️ お出かけプラン"],
    index=0
)

st.sidebar.markdown("---")

# モード別の説明
if mode == "🌿 お問い合わせ":
    st.sidebar.info("""
    **Growviaについて知りたいことを質問してください**
    
    • サービス内容
    • 料金プラン
    • 申し込み方法
    • その他ご質問
    """)
    
elif mode == "💭 子育て相談":
    st.sidebar.info("""
    **非認知能力育成の専門家が回答します**
    
    • 子育ての悩み
    • 非認知能力の育て方
    • 年齢別のアドバイス
    • 日常での実践方法
    """)
    
    child_age = st.sidebar.number_input(
        "お子さまの年齢（任意）",
        min_value=0,
        max_value=12,
        value=3,
        help="年齢を入力すると、より具体的なアドバイスができます"
    )
    
else:  # お出かけプラン
    st.sidebar.info("""
    **非認知能力を育むお出かけプランを提案します**
    
    • 都内・近郊のスポット
    • 年齢に合わせた内容
    • 時間・予算に応じた設計
    """)
    
    child_age = st.sidebar.number_input(
        "お子さまの年齢",
        min_value=2,
        max_value=12,
        value=5,
        help="お子さまの年齢を教えてください"
    )
    
    duration = st.sidebar.selectbox(
        "お出かけ時間",
        ["半日（3〜4時間）", "1日（6〜8時間）", "週末2日間"]
    )
    
    area = st.sidebar.selectbox(
        "希望エリア",
        ["東京23区内", "多摩地域", "神奈川", "埼玉", "千葉", "どこでもOK"]
    )

st.sidebar.markdown("---")

# ===== サイドバー：会話履歴機能 =====
st.sidebar.subheader("📚 会話履歴")

with st.sidebar.expander("📖 過去の会話を見る", expanded=False):
    recent_convs = conv_manager.get_recent_conversations(limit=5)
    
    if recent_convs:
        for i, conv in enumerate(recent_convs):
            timestamp = datetime.fromisoformat(conv['timestamp'])
            with st.container():
                st.caption(f"{timestamp.strftime('%m/%d %H:%M')} - {conv['mode']}")
                if st.button(f"📄 {conv['user_message'][:20]}...", key=f"history_{i}"):
                    # 過去の会話を表示
                    st.session_state.show_history = conv
    else:
        st.info("まだ会話履歴がありません")

with st.sidebar.expander("📊 月次レポート", expanded=False):
    if st.button("📈 今月のレポートを表示"):
        report = conv_manager.generate_monthly_report()
        st.success(report['summary'])
        
        if report['total'] > 0:
            st.write("**モード別利用回数:**")
            for mode_name, count in report['modes'].items():
                st.write(f"- {mode_name}: {count}回")

with st.sidebar.expander("💾 会話をエクスポート", expanded=False):
    if st.button("📥 全ての会話をダウンロード"):
        export_text = conv_manager.export_conversations_to_text()
        st.download_button(
            label="📄 テキストファイルをダウンロード",
            data=export_text,
            file_name=f"growvia_conversations_{datetime.now().strftime('%Y%m%d')}.txt",
            mime="text/plain"
        )

st.sidebar.markdown("---")
st.sidebar.markdown("""
<div style="padding: 1rem; background: rgba(255, 255, 255, 0.9); backdrop-filter: blur(10px); border-radius: 12px; border: 1px solid rgba(16, 185, 129, 0.2); text-align: center; font-size: 0.85rem; color: #6b7280; box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);">
    <strong>Powered by Claude 4.6 × Growvia</strong><br>
    <span style="font-size: 0.75rem;">体験型教育のパイオニア</span>
</div>
""", unsafe_allow_html=True)

# ===== セッション状態の初期化 =====
if "messages" not in st.session_state:
    st.session_state.messages = []
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "current_mode" not in st.session_state:
    st.session_state.current_mode = mode
if "show_history" not in st.session_state:
    st.session_state.show_history = None

# モードが変わったら履歴をリセット
if st.session_state.current_mode != mode:
    st.session_state.messages = []
    st.session_state.chat_history = []
    st.session_state.current_mode = mode

# ===== 過去の会話表示 =====
if st.session_state.show_history:
    conv = st.session_state.show_history
    st.info("📖 過去の会話を表示中")
    
    with st.chat_message("user"):
        timestamp = datetime.fromisoformat(conv['timestamp'])
        st.caption(f"{timestamp.strftime('%Y年%m月%d日 %H:%M')}")
        st.markdown(conv['user_message'])
    
    with st.chat_message("assistant"):
        st.markdown(conv['assistant_message'])
    
    if st.button("✖️ 閉じる"):
        st.session_state.show_history = None
        st.rerun()
    
    st.markdown("---")

# ===== 過去のチャット履歴を表示 =====
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# ===== ユーザー入力 =====
placeholder_texts = {
    "🌿 お問い合わせ": "例：スイミングスクールの料金を教えてください",
    "💭 子育て相談": "例：3歳の子供が友達とうまく遊べません...",
    "🗺️ お出かけプラン": "例：非認知能力を育てるお出かけ先を教えて"
}

if prompt := st.chat_input(placeholder_texts[mode]):
    
    # ユーザーメッセージを表示
    with st.chat_message("user"):
        st.markdown(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})
    
    # AI回答を生成
    with st.chat_message("assistant"):
        with st.spinner("考え中..."):
            
            metadata = {}
            
            if mode == "🌿 お問い合わせ":
                answer = get_answer(prompt, st.session_state.chat_history)
                
            elif mode == "💭 子育て相談":
                context = f"（お子さまの年齢: {child_age}歳）" if child_age > 0 else ""
                answer = get_consultation(prompt + context, st.session_state.chat_history)
                metadata = {"child_age": child_age}
                
            else:  # お出かけプラン
                plan_context = f"""
【条件】
- お子さまの年齢: {child_age}歳
- お出かけ時間: {duration}
- 希望エリア: {area}
"""
                answer = get_outing_plan(prompt + plan_context, st.session_state.chat_history)
                metadata = {
                    "child_age": child_age,
                    "duration": duration,
                    "area": area
                }
        
        st.markdown(answer)
    
    # 履歴を保存（セッション）
    st.session_state.messages.append({"role": "assistant", "content": answer})
    st.session_state.chat_history.append((prompt, answer))
    
    # 会話を永続化保存
    conv_manager.save_conversation(
        mode=mode,
        user_message=prompt,
        assistant_message=answer,
        metadata=metadata
    )

# ===== リセットボタン =====
if st.session_state.messages:
    col1, col2, col3 = st.columns([1, 1, 3])
    with col1:
        if st.button("🗑️ 会話をリセット", use_container_width=True):
            st.session_state.messages = []
            st.session_state.chat_history = []
            st.rerun()