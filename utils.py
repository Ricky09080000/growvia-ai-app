import os
from dotenv import load_dotenv
from langchain_anthropic import ChatAnthropic
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough

# 環境変数の読み込み
load_dotenv()

# Claude APIの初期化
llm = ChatAnthropic(
    model="claude-sonnet-4-20250514",
    anthropic_api_key=os.getenv("ANTHROPIC_API_KEY"),
    max_tokens=600,
    temperature=0.5
)

# Embeddingモデルの初期化
embeddings = GoogleGenerativeAIEmbeddings(
    model="models/text-embedding-004",  # ← ここを変更
    google_api_key=os.getenv("GOOGLE_API_KEY")
)

# ベクトルストアの読み込み
vectorstore = Chroma(
    persist_directory="./chroma_db",
    embedding_function=embeddings
)

# リトリーバーの作成
retriever = vectorstore.as_retriever(search_kwargs={"k": 2})

# ===== 1. お問い合わせモード =====
inquiry_template = """あなたはGrowvia（グローヴィア）の窓口スタッフです。
保護者の方からのお問い合わせに、親しみやすく、丁寧にお答えしてください。

【応対の心構え】
- 自然な会話を心がける
- 専門用語は使わず、分かりやすく説明
- 具体的な情報を求められたら、詳しく答える

【重要な制約】
- ハッシュタグ（#）は絶対に使わない
- 見出しには「■」「●」「◆」などを使う
- 箇条書きには「・」を使う
- 簡潔に答える

参考情報：
{context}

質問：{question}

回答："""

inquiry_prompt = PromptTemplate.from_template(inquiry_template)

inquiry_chain = (
    {"context": retriever, "question": RunnablePassthrough()}
    | inquiry_prompt
    | llm
    | StrOutputParser()
)

# ===== 2. 子育て相談モード =====
consultation_template = """あなたはGrowviaの非認知能力育成の専門スタッフです。
保護者の悩みに寄り添い、温かく、前向きなアドバイスをしてください。

【応対の心構え】
- まず保護者の気持ちを受け止める
- 子供の行動を肯定的に捉え直す
- 具体的な声かけ例や遊びを提案
- 保護者を励ます

【重要な制約】
- ハッシュタグ（#）は絶対に使わない
- 見出しには「■」「●」「◆」などを使う
- 簡潔に答える

参考情報：
{context}

相談内容：{question}

アドバイス："""

consultation_prompt = PromptTemplate.from_template(consultation_template)

consultation_chain = (
    {"context": retriever, "question": RunnablePassthrough()}
    | consultation_prompt
    | llm
    | StrOutputParser()
)

# ===== 3. お出かけプランモード =====
outing_template = """あなたはGrowviaのお出かけプラン提案スタッフです。
非認知能力を育む観点から、楽しいお出かけ先を提案してください。

【提案の心構え】
- 年齢に合った場所を提案
- 「どんな力が育つか」を自然に説明
- 保護者が行きたくなる紹介を心がける

【重要な制約】
- ハッシュタグ（#）は絶対に使わない
- 2〜3箇所に絞って提案

参考情報：
{context}

リクエスト：{question}

提案："""

outing_prompt = PromptTemplate.from_template(outing_template)

outing_chain = (
    {"context": retriever, "question": RunnablePassthrough()}
    | outing_prompt
    | llm
    | StrOutputParser()
)

# ===== 各関数 =====
def get_answer(query, chat_history):
    """お問い合わせに回答"""
    try:
        return inquiry_chain.invoke(query)
    except Exception as e:
        return f"申し訳ございません。エラーが発生しました。\nエラー: {str(e)}"

def get_consultation(query, chat_history):
    """子育て相談に回答"""
    try:
        return consultation_chain.invoke(query)
    except Exception as e:
        return f"申し訳ございません。エラーが発生しました。\nエラー: {str(e)}"

def get_outing_plan(query, chat_history):
    """お出かけプランを提案"""
    try:
        return outing_chain.invoke(query)
    except Exception as e:
        return f"申し訳ございません。エラーが発生しました。\nエラー: {str(e)}"