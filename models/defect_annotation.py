from models.db import get_connection

class DefectAnnotation:
    def __init__(self, id=None, image_id=None, defect_type='',
                 bbox_coords=None, operator=None, created_time=None, status='active'):
        self.id = id
        self.image_id = image_id
        self.defect_type = defect_type
        self.bbox_coords = bbox_coords
        self.operator = operator
        self.created_time = created_time
        self.status = status

class DefectAnnotationDAO:
    def create(self, obj):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                sql = """INSERT INTO defect_annotation
                    (image_id, defect_type, bbox_coords, operator, status)
                    VALUES (%s,%s,%s,%s,%s)"""
                cur.execute(sql, (obj.image_id, obj.defect_type, obj.bbox_coords,
                    obj.operator, obj.status))
                return cur.lastrowid
        finally:
            conn.close()

    def get_by_id(self, id):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM defect_annotation WHERE id=%s", (id,))
                return cur.fetchone()
        finally:
            conn.close()

    def update(self, id, data):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                fields = ', '.join(f"{k}=%s" for k in data)
                sql = f"UPDATE defect_annotation SET {fields} WHERE id=%s"
                cur.execute(sql, list(data.values()) + [id])
        finally:
            conn.close()

    def delete(self, id):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("DELETE FROM defect_annotation WHERE id=%s", (id,))
        finally:
            conn.close()

    def list_by_image(self, image_id):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM defect_annotation WHERE image_id=%s", (image_id,))
                return cur.fetchall()
        finally:
            conn.close()

    def get_all(self):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM defect_annotation ORDER BY created_time DESC")
                return cur.fetchall()
        finally:
            conn.close()
