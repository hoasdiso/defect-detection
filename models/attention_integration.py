from models.db import get_connection

class AttentionIntegration:
    def __init__(self, id=None, module_type='CBAM', position=None,
                 scaling_factor=1.0, status='enabled', created_at=None,
                 last_modified_by=None, comment=None):
        self.id = id
        self.module_type = module_type
        self.position = position
        self.scaling_factor = scaling_factor
        self.status = status
        self.created_at = created_at
        self.last_modified_by = last_modified_by
        self.comment = comment

class AttentionIntegrationDAO:
    def create(self, obj):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                sql = """INSERT INTO attention_integration
                    (module_type, position, scaling_factor, status, last_modified_by, comment)
                    VALUES (%s,%s,%s,%s,%s,%s)"""
                cur.execute(sql, (obj.module_type, obj.position, obj.scaling_factor,
                    obj.status, obj.last_modified_by, obj.comment))
                return cur.lastrowid
        finally:
            conn.close()

    def get_by_id(self, id):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM attention_integration WHERE id=%s", (id,))
                return cur.fetchone()
        finally:
            conn.close()

    def update(self, id, data):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                fields = ', '.join(f"{k}=%s" for k in data)
                sql = f"UPDATE attention_integration SET {fields} WHERE id=%s"
                cur.execute(sql, list(data.values()) + [id])
        finally:
            conn.close()

    def delete(self, id):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("DELETE FROM attention_integration WHERE id=%s", (id,))
        finally:
            conn.close()

    def get_all(self):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM attention_integration ORDER BY created_at DESC")
                return cur.fetchall()
        finally:
            conn.close()
