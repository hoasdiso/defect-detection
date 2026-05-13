from models.db import get_connection

class DefectVisualization:
    def __init__(self, id=None, image_id=None, defect_count=0, heatmap_path=None,
                 visualization_result_path=None, status='pending',
                 created_time=None, updated_time=None):
        self.id = id
        self.image_id = image_id
        self.defect_count = defect_count
        self.heatmap_path = heatmap_path
        self.visualization_result_path = visualization_result_path
        self.status = status
        self.created_time = created_time
        self.updated_time = updated_time

class DefectVisualizationDAO:
    def create(self, obj):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                sql = """INSERT INTO defect_visualization
                    (image_id, defect_count, heatmap_path, visualization_result_path, status)
                    VALUES (%s,%s,%s,%s,%s)"""
                cur.execute(sql, (obj.image_id, obj.defect_count, obj.heatmap_path,
                    obj.visualization_result_path, obj.status))
                return cur.lastrowid
        finally:
            conn.close()

    def get_by_id(self, id):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM defect_visualization WHERE id=%s", (id,))
                return cur.fetchone()
        finally:
            conn.close()

    def update(self, id, data):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                fields = ', '.join(f"{k}=%s" for k in data)
                sql = f"UPDATE defect_visualization SET {fields} WHERE id=%s"
                cur.execute(sql, list(data.values()) + [id])
        finally:
            conn.close()

    def delete(self, id):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("DELETE FROM defect_visualization WHERE id=%s", (id,))
        finally:
            conn.close()

    def list_all(self):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM defect_visualization ORDER BY created_time DESC")
                return cur.fetchall()
        finally:
            conn.close()
