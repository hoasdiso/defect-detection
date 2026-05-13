from models.db import get_connection

class ModelEvaluation:
    def __init__(self, id=None, training_task_id=None, test_dataset_id=None,
                 precision=None, recall=None, mAP=None, eval_status='pending',
                 eval_time=None, eval_datetime=None, f1_score=None):
        self.id = id
        self.training_task_id = training_task_id
        self.test_dataset_id = test_dataset_id
        self.precision = precision
        self.recall = recall
        self.mAP = mAP
        self.eval_status = eval_status
        self.eval_time = eval_time
        self.eval_datetime = eval_datetime
        self.f1_score = f1_score

class ModelEvaluationDAO:
    def create(self, obj):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                sql = """INSERT INTO model_evaluation
                    (training_task_id, test_dataset_id, `precision`, `recall`, mAP,
                     eval_status, eval_time, f1_score)
                    VALUES (%s,%s,%s,%s,%s,%s,%s,%s)"""
                cur.execute(sql, (obj.training_task_id, obj.test_dataset_id, obj.precision,
                    obj.recall, obj.mAP, obj.eval_status, obj.eval_time, obj.f1_score))
                return cur.lastrowid
        finally:
            conn.close()

    def get_by_id(self, id):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM model_evaluation WHERE id=%s", (id,))
                return cur.fetchone()
        finally:
            conn.close()

    def update(self, id, data):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                fields = ', '.join(f"{k}=%s" for k in data)
                sql = f"UPDATE model_evaluation SET {fields} WHERE id=%s"
                cur.execute(sql, list(data.values()) + [id])
        finally:
            conn.close()

    def delete(self, id):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("DELETE FROM model_evaluation WHERE id=%s", (id,))
        finally:
            conn.close()

    def list_all(self):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM model_evaluation ORDER BY eval_datetime DESC")
                return cur.fetchall()
        finally:
            conn.close()
