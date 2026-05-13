from models.db import get_connection
import json

class ImagePreprocessing:
    def __init__(self, id=None, method='', params=None, output_format='jpg',
                 raw_image_id=None, status='pending', created_time=None,
                 updated_time=None, output_path=None, operator=None):
        self.id = id
        self.method = method
        self.params = params
        self.output_format = output_format
        self.raw_image_id = raw_image_id
        self.status = status
        self.created_time = created_time
        self.updated_time = updated_time
        self.output_path = output_path
        self.operator = operator

class ImagePreprocessingDAO:
    def insert(self, obj):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                params_json = json.dumps(obj.params) if obj.params and not isinstance(obj.params, str) else obj.params
                sql = """INSERT INTO image_preprocessing
                    (method, params, output_format, raw_image_id, status, output_path, operator)
                    VALUES (%s,%s,%s,%s,%s,%s,%s)"""
                cur.execute(sql, (obj.method, params_json, obj.output_format,
                    obj.raw_image_id, obj.status, obj.output_path, obj.operator))
                return cur.lastrowid
        finally:
            conn.close()

    def get_by_id(self, id):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM image_preprocessing WHERE id=%s", (id,))
                return cur.fetchone()
        finally:
            conn.close()

    def update(self, id, data):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                fields = ', '.join(f"{k}=%s" for k in data)
                sql = f"UPDATE image_preprocessing SET {fields} WHERE id=%s"
                cur.execute(sql, list(data.values()) + [id])
        finally:
            conn.close()

    def delete(self, id):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("DELETE FROM image_preprocessing WHERE id=%s", (id,))
        finally:
            conn.close()

    def get_all(self):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM image_preprocessing ORDER BY created_time DESC")
                return cur.fetchall()
        finally:
            conn.close()

    def execute_preprocessing(self, id):
        self.update(id, {'status': 'running'})
        # 实际预处理逻辑由外部调用，此处更新状态
        self.update(id, {'status': 'done'})
