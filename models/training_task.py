from models.db import get_connection
import json

class TrainingTask:
    def __init__(self, id=None, task_name='', model_version=None, device_type='cuda',
                 status='pending', start_time=None, end_time=None, progress=0,
                 log_path=None, config_snapshot=None):
        self.id = id
        self.task_name = task_name
        self.model_version = model_version
        self.device_type = device_type
        self.status = status
        self.start_time = start_time
        self.end_time = end_time
        self.progress = progress
        self.log_path = log_path
        self.config_snapshot = config_snapshot

class TrainingTaskDAO:
    def create(self, obj):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cs_json = json.dumps(obj.config_snapshot) if obj.config_snapshot and not isinstance(obj.config_snapshot, str) else obj.config_snapshot
                sql = """INSERT INTO training_tasks
                    (task_name, model_version, device_type, status, progress, log_path, config_snapshot)
                    VALUES (%s,%s,%s,%s,%s,%s,%s)"""
                cur.execute(sql, (obj.task_name, obj.model_version, obj.device_type,
                    obj.status, obj.progress, obj.log_path, cs_json))
                return cur.lastrowid
        finally:
            conn.close()

    def get_by_id(self, id):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM training_tasks WHERE id=%s", (id,))
                return cur.fetchone()
        finally:
            conn.close()

    def update(self, id, data):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                fields = ', '.join(f"{k}=%s" for k in data)
                sql = f"UPDATE training_tasks SET {fields} WHERE id=%s"
                cur.execute(sql, list(data.values()) + [id])
        finally:
            conn.close()

    def delete(self, id):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("DELETE FROM training_tasks WHERE id=%s", (id,))
        finally:
            conn.close()

    def list_all(self):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM training_tasks ORDER BY id DESC")
                return cur.fetchall()
        finally:
            conn.close()
