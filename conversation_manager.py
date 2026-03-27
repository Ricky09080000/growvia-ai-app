import json
import os
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Tuple
from collections import Counter
import re

class ConversationManager:
    """会話履歴の管理クラス"""
    
    def __init__(self, base_dir: str = "conversations"):
        self.base_dir = Path(base_dir)
        self.base_dir.mkdir(exist_ok=True)
        
    def _get_user_file(self, user_id: str = "default") -> Path:
        """ユーザーごとの会話ファイルパスを取得"""
        return self.base_dir / f"{user_id}_conversations.json"
    
    def save_conversation(
        self, 
        mode: str, 
        user_message: str, 
        assistant_message: str,
        metadata: Dict = None,
        user_id: str = "default"
    ):
        """会話を保存"""
        filepath = self._get_user_file(user_id)
        
        # 既存の会話を読み込み
        conversations = self._load_all_conversations(user_id)
        
        # 新しい会話を追加
        new_conversation = {
            "timestamp": datetime.now().isoformat(),
            "mode": mode,
            "user_message": user_message,
            "assistant_message": assistant_message,
            "metadata": metadata or {}
        }
        
        conversations.append(new_conversation)
        
        # 保存
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(conversations, f, ensure_ascii=False, indent=2)
    
    def _load_all_conversations(self, user_id: str = "default") -> List[Dict]:
        """全ての会話を読み込み"""
        filepath = self._get_user_file(user_id)
        
        if not filepath.exists():
            return []
        
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def get_recent_conversations(
        self, 
        limit: int = 10, 
        mode: str = None,
        user_id: str = "default"
    ) -> List[Dict]:
        """最近の会話を取得"""
        conversations = self._load_all_conversations(user_id)
        
        # モードでフィルタリング
        if mode:
            conversations = [c for c in conversations if c['mode'] == mode]
        
        # 最新順にソートして指定件数取得
        conversations.sort(key=lambda x: x['timestamp'], reverse=True)
        return conversations[:limit]
    
    def search_conversations(
        self, 
        keyword: str, 
        user_id: str = "default"
    ) -> List[Dict]:
        """キーワードで会話を検索"""
        conversations = self._load_all_conversations(user_id)
        
        results = []
        for conv in conversations:
            if (keyword.lower() in conv['user_message'].lower() or 
                keyword.lower() in conv['assistant_message'].lower()):
                results.append(conv)
        
        return results
    
    def get_conversations_by_date(
        self,
        start_date: str,
        end_date: str = None,
        user_id: str = "default"
    ) -> List[Dict]:
        """期間で会話を取得"""
        conversations = self._load_all_conversations(user_id)
        
        if not end_date:
            end_date = datetime.now().isoformat()
        
        results = []
        for conv in conversations:
            if start_date <= conv['timestamp'] <= end_date:
                results.append(conv)
        
        return results
    
    def get_statistics(self, user_id: str = "default") -> Dict:
        """会話統計を取得"""
        conversations = self._load_all_conversations(user_id)
        
        if not conversations:
            return {
                "total_conversations": 0,
                "modes": {},
                "keywords": [],
                "first_conversation": None,
                "last_conversation": None
            }
        
        # モード別カウント
        mode_counter = Counter([c['mode'] for c in conversations])
        
        # キーワード抽出（日本語対応）
        all_text = " ".join([c['user_message'] for c in conversations])
        # 簡易的なキーワード抽出（2文字以上のひらがな・カタカナ・漢字）
        keywords = re.findall(r'[ぁ-んァ-ヶー一-龠]{2,}', all_text)
        keyword_counter = Counter(keywords)
        
        return {
            "total_conversations": len(conversations),
            "modes": dict(mode_counter),
            "top_keywords": keyword_counter.most_common(10),
            "first_conversation": conversations[0]['timestamp'],
            "last_conversation": conversations[-1]['timestamp'],
            "conversations_this_month": self._count_this_month(conversations)
        }
    
    def _count_this_month(self, conversations: List[Dict]) -> int:
        """今月の会話数をカウント"""
        current_month = datetime.now().strftime("%Y-%m")
        count = 0
        for conv in conversations:
            if conv['timestamp'].startswith(current_month):
                count += 1
        return count
    
    def generate_monthly_report(self, user_id: str = "default") -> Dict:
        """月次レポートを生成"""
        current_month = datetime.now().strftime("%Y-%m")
        conversations = self.get_conversations_by_date(
            start_date=f"{current_month}-01",
            user_id=user_id
        )
        
        if not conversations:
            return {
                "month": current_month,
                "total": 0,
                "summary": "今月はまだ相談がありません。"
            }
        
        # モード別集計
        mode_counter = Counter([c['mode'] for c in conversations])
        
        # 相談内容からキーワード抽出
        all_user_messages = " ".join([c['user_message'] for c in conversations])
        keywords = re.findall(r'[ぁ-んァ-ヶー一-龠]{2,}', all_user_messages)
        top_keywords = Counter(keywords).most_common(5)
        
        # サマリー生成
        mode_names = {
            "🌿 お問い合わせ": "サービス",
            "💭 子育て相談": "子育て",
            "🗺️ お出かけプラン": "お出かけ"
        }
        
        most_used_mode = mode_counter.most_common(1)[0]
        mode_name = mode_names.get(most_used_mode[0], most_used_mode[0])
        
        summary = f"""
今月は合計{len(conversations)}回ご利用いただきました。

【最も多いご相談】
{mode_name}に関するご相談が{most_used_mode[1]}回ありました。

【注目キーワード】
{', '.join([kw[0] for kw in top_keywords[:5]])}

継続的なご利用、ありがとうございます！
        """.strip()
        
        return {
            "month": current_month,
            "total": len(conversations),
            "modes": dict(mode_counter),
            "top_keywords": top_keywords,
            "summary": summary
        }
    
    def export_conversations_to_text(
        self,
        user_id: str = "default",
        mode: str = None
    ) -> str:
        """会話履歴をテキスト形式でエクスポート"""
        conversations = self._load_all_conversations(user_id)
        
        if mode:
            conversations = [c for c in conversations if c['mode'] == mode]
        
        output = "=" * 60 + "\n"
        output += "Growvia AI 会話履歴\n"
        output += f"エクスポート日時: {datetime.now().strftime('%Y年%m月%d日 %H:%M')}\n"
        output += "=" * 60 + "\n\n"
        
        for i, conv in enumerate(conversations, 1):
            timestamp = datetime.fromisoformat(conv['timestamp'])
            output += f"【会話 {i}】\n"
            output += f"日時: {timestamp.strftime('%Y年%m月%d日 %H:%M')}\n"
            output += f"モード: {conv['mode']}\n"
            output += "-" * 60 + "\n"
            output += f"質問:\n{conv['user_message']}\n\n"
            output += f"回答:\n{conv['assistant_message']}\n"
            output += "=" * 60 + "\n\n"
        
        return output
    
    def delete_old_conversations(
        self,
        days: int = 90,
        user_id: str = "default"
    ) -> int:
        """古い会話を削除（指定日数より前）"""
        conversations = self._load_all_conversations(user_id)
        
        cutoff_date = datetime.now()
        cutoff_date = cutoff_date.replace(day=cutoff_date.day - days)
        cutoff_str = cutoff_date.isoformat()
        
        new_conversations = [
            c for c in conversations 
            if c['timestamp'] >= cutoff_str
        ]
        
        deleted_count = len(conversations) - len(new_conversations)
        
        # 保存
        filepath = self._get_user_file(user_id)
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(new_conversations, f, ensure_ascii=False, indent=2)
        
        return deleted_count