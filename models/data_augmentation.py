from models.db import get_connection
import json

class DataAugmentation:
    def __init__(self, id=None, technique_name='', apply_probability=0.5,
                 apply_object=None, params=None, enable_status=1,
                 created_time=None, updated_time=None):
        self.id = id
        self.technique_name = technique_name
        self.apply_probability = apply_probability
        self.apply_object = apply_object
        self.params = params
        self.enable_status = enable_status
        self.created_time = created_time
        self.updated_time = updated_time

    def to_dict(self):
        return {
            'id': self.id,
            'technique_name': self.technique_name,
            'apply_probability': self.apply_probability,
            'apply_object': self.apply_object,
            'params': self.params,
            'enable_status': self.enable_status
        }

class DataAugmentationDAO:
    def create(self, obj):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                params_json = json.dumps(obj.params) if obj.params and not isinstance(obj.params, str) else obj.params
                sql = """INSERT INTO data_augmentation
                    (technique_name, apply_probability, apply_object, params, enable_status)
                    VALUES (%s,%s,%s,%s,%s)"""
                cur.execute(sql, (obj.technique_name, obj.apply_probability,
                    obj.apply_object, params_json, obj.enable_status))
                return cur.lastrowid
        finally:
            conn.close()

    def get_by_id(self, id):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM data_augmentation WHERE id=%s", (id,))
                return cur.fetchone()
        finally:
            conn.close()

    def update(self, id, data):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                fields = ', '.join(f"{k}=%s" for k in data)
                sql = f"UPDATE data_augmentation SET {fields} WHERE id=%s"
                cur.execute(sql, list(data.values()) + [id])
        finally:
            conn.close()

    def delete(self, id):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("DELETE FROM data_augmentation WHERE id=%s", (id,))
        finally:
            conn.close()

    def list_all(self):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM data_augmentation ORDER BY created_time DESC")
                return cur.fetchall()
        finally:
            conn.close()
