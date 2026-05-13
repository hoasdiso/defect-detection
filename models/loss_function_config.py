from models.db import get_connection
import json

class LossFunctionConfig:
    def __init__(self, id=None, loss_type='', weight_params=None,
                 optimizer_id=None, advanced_config=None, status='active',
                 created_time=None, updated_time=None):
        self.id = id
        self.loss_type = loss_type
        self.weight_params = weight_params
        self.optimizer_id = optimizer_id
        self.advanced_config = advanced_config
        self.status = status
        self.created_time = created_time
        self.updated_time = updated_time

class LossFunctionDAO:
    def connect(self):
        return get_connection()

    def close(self, conn):
        conn.close()

    def create(self, obj):
        conn = self.connect()
        try:
            with conn.cursor() as cur:
                wp_json = json.dumps(obj.weight_params) if obj.weight_params and not isinstance(obj.weight_params, str) else obj.weight_params
                ac_json = json.dumps(obj.advanced_config) if obj.advanced_config and not isinstance(obj.advanced_config, str) else obj.advanced_config
                sql = """INSERT INTO loss_function_config
                    (loss_type, weight_params, optimizer_id, advanced_config, status)
                    VALUES (%s,%s,%s,%s,%s)"""
                cur.execute(sql, (obj.loss_type, wp_json, obj.optimizer_id, ac_json, obj.status))
                return cur.lastrowid
        finally:
            self.close(conn)

    def get_by_id(self, id):
        conn = self.connect()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM loss_function_config WHERE id=%s", (id,))
                return cur.fetchone()
        finally:
            self.close(conn)

    def update(self, id, data):
        conn = self.connect()
        try:
            with conn.cursor() as cur:
                fields = ', '.join(f"{k}=%s" for k in data)
                sql = f"UPDATE loss_function_config SET {fields} WHERE id=%s"
                cur.execute(sql, list(data.values()) + [id])
        finally:
            self.close(conn)

    def delete(self, id):
        conn = self.connect()
        try:
            with conn.cursor() as cur:
                cur.execute("DELETE FROM loss_function_config WHERE id=%s", (id,))
        finally:
            self.close(conn)

    def list_all(self):
        conn = self.connect()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM loss_function_config ORDER BY created_time DESC")
                return cur.fetchall()
        finally:
            self.close(conn)
