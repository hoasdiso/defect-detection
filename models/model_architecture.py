from models.db import get_connection

class ModelArchitecture:
    def __init__(self, id=None, base_model='YOLOv8n', input_size='640x640',
                 backbone=None, neck_config=None, head_type=None,
                 anchor_setting=None, status='active',
                 created_time=None, updated_time=None):
        self.id = id
        self.base_model = base_model
        self.input_size = input_size
        self.backbone = backbone
        self.neck_config = neck_config
        self.head_type = head_type
        self.anchor_setting = anchor_setting
        self.status = status
        self.created_time = created_time
        self.updated_time = updated_time

class ModelArchitectureDAO:
    def create(self, obj):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                sql = """INSERT INTO model_architecture
                    (base_model, input_size, backbone, neck_config, head_type, anchor_setting, status)
                    VALUES (%s,%s,%s,%s,%s,%s,%s)"""
                cur.execute(sql, (obj.base_model, obj.input_size, obj.backbone,
                    obj.neck_config, obj.head_type, obj.anchor_setting, obj.status))
                return cur.lastrowid
        finally:
            conn.close()

    def get_by_id(self, id):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM model_architecture WHERE id=%s", (id,))
                return cur.fetchone()
        finally:
            conn.close()

    def update(self, id, data):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                fields = ', '.join(f"{k}=%s" for k in data)
                sql = f"UPDATE model_architecture SET {fields} WHERE id=%s"
                cur.execute(sql, list(data.values()) + [id])
        finally:
            conn.close()

    def delete(self, id):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("DELETE FROM model_architecture WHERE id=%s", (id,))
        finally:
            conn.close()

    def list_all(self):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM model_architecture ORDER BY created_time DESC")
                return cur.fetchall()
        finally:
            conn.close()
