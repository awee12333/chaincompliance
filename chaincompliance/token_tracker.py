from .db import get_db
from .models import TokenUsage
class TokenTracker:
    def __init__(self, run_id: str, db_path: str | None = None):
        self.run_id = run_id
        self.conn = get_db(db_path)
    def record(self, agent_name: str, prompt_tokens: int, completion_tokens: int, model: str = ""):
        total = prompt_tokens + completion_tokens
        self.conn.execute("INSERT INTO token_usage (run_id,agent_name,prompt_tokens,completion_tokens,total_tokens,model) VALUES (?,?,?,?,?,?)",
            (self.run_id, agent_name, prompt_tokens, completion_tokens, total, model))
        self.conn.commit()
    def get_total(self) -> int:
        row = self.conn.execute("SELECT COALESCE(SUM(total_tokens),0) as t FROM token_usage WHERE run_id=?", (self.run_id,)).fetchone()
        return row["t"]
