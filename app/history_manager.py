from config.settings import MAX_HISTORY_PER_USER

class HistoryManager:
    def __init__(self):
        self.user_histories = {}
    
    def add_message(self, user_id, question, answer):
        """Add message to user history"""
        if user_id not in self.user_histories:
            self.user_histories[user_id] = []
        
        self.user_histories[user_id].append((question, answer))
        
        # Keep only last N messages
        if len(self.user_histories[user_id]) > MAX_HISTORY_PER_USER:
            self.user_histories[user_id] = self.user_histories[user_id][-MAX_HISTORY_PER_USER:]
    
    def get_user_history(self, user_id):
        """Get user's message history"""
        return self.user_histories.get(user_id, [])