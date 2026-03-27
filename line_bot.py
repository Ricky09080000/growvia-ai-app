import os
from flask import Flask, request, abort
from linebot import LineBotApi, WebhookHandler
from linebot.exceptions import InvalidSignatureError
from linebot.models import MessageEvent, TextMessage, TextSendMessage
from dotenv import load_dotenv
from utils import get_answer, get_consultation, get_outing_plan
from conversation_manager import ConversationManager

# 環境変数の読み込み
load_dotenv()

# LINE Bot の初期化
app = Flask(__name__)
line_bot_api = LineBotApi(os.getenv('LINE_CHANNEL_ACCESS_TOKEN'))
handler = WebhookHandler(os.getenv('LINE_CHANNEL_SECRET'))

# 会話管理システムの初期化
conv_manager = ConversationManager()

# ユーザーごとのモードを保存
user_modes = {}

@app.route("/callback", methods=['POST'])
def callback():
    """LINE Webhook エンドポイント"""
    signature = request.headers['X-Line-Signature']
    body = request.get_data(as_text=True)
    
    try:
        handler.handle(body, signature)
    except InvalidSignatureError:
        abort(400)
    
    return 'OK'

@handler.add(MessageEvent, message=TextMessage)
def handle_message(event):
    """メッセージ受信時の処理"""
    user_id = event.source.user_id
    user_message = event.message.text
    
    # モード切替の処理
    if user_message in ["お問い合わせ", "🌿 お問い合わせ"]:
        user_modes[user_id] = "inquiry"
        reply_text = "お問い合わせモードに切り替えました。\nGrowviaについて何でもお聞きください！"
        
    elif user_message in ["子育て相談", "💭 子育て相談"]:
        user_modes[user_id] = "consultation"
        reply_text = "子育て相談モードに切り替えました。\n非認知能力についてご相談ください！"
        
    elif user_message in ["お出かけプラン", "🗺️ お出かけプラン"]:
        user_modes[user_id] = "outing"
        reply_text = "お出かけプランモードに切り替えました。\nお子さまの年齢とエリアを教えてください！"
    
    else:
        # 現在のモードで回答生成
        current_mode = user_modes.get(user_id, "inquiry")
        
        try:
            if current_mode == "inquiry":
                reply_text = get_answer(user_message, [])
                mode_name = "🌿 お問い合わせ"
                
            elif current_mode == "consultation":
                reply_text = get_consultation(user_message, [])
                mode_name = "💭 子育て相談"
                
            else:  # outing
                reply_text = get_outing_plan(user_message, [])
                mode_name = "🗺️ お出かけプラン"
            
            # 会話を保存
            conv_manager.save_conversation(
                mode=mode_name,
                user_message=user_message,
                assistant_message=reply_text,
                user_id=user_id
            )
            
        except Exception as e:
            reply_text = f"申し訳ございません。エラーが発生しました。\nもう一度お試しください。"
            print(f"Error: {e}")
    
    # 返信
    line_bot_api.reply_message(
        event.reply_token,
        TextSendMessage(text=reply_text)
    )

if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    app.run(host='0.0.0.0', port=port, debug=True)