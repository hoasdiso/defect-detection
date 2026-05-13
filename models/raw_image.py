from models.db import get_connection
import json

class RawImage:
    def __init__(self, id=None, filename='', file_path='', resolution=None,
                 width=None, height=None, file_size=None, source_type=None,
                 upload_time=None, device_id=None, line_id=None,
                 detect_status=0, remarks=None):
        self.id = id
        self.filename = filename
        self.file_path = file_path
        self.resolution = resolution
        self.width = width
        self.height = height
        self.file_size = file_size
        self.source_type = source_type
        self.upload_time = upload_time
        self.device_id = device_id
        self.line_id = line_id
        self.detect_status = detect_status
        self.remarks = remarks

class RawImageDAO:
    def insert(self, obj):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                sql = """INSERT INTO raw_images
                    (filename, file_path, resolution, width, height, file_size,
                     source_type, device_id, line_id, detect_status, remarks)
                    VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)"""
                cur.execute(sql, (obj.filename, obj.file_path, obj.resolution,
                    obj.width, obj.height, obj.file_size, obj.source_type,
                    obj.device_id, obj.line_id, obj.detect_status, obj.remarks))
                return cur.lastrowid
        finally:
            conn.close()

    def get_by_id(self, id):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM raw_images WHERE id=%s", (id,))
                return cur.fetchone()
        finally:
            conn.close()

    def update(self, id, data):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                fields = ', '.join(f"{k}=%s" for k in data)
                sql = f"UPDATE raw_images SET {fields} WHERE id=%s"
                cur.execute(sql, list(data.values()) + [id])
        finally:
            conn.close()

    def delete(self, id):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("DELETE FROM raw_images WHERE id=%s", (id,))
        finally:
            conn.close()

    def get_all(self):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM raw_images ORDER BY upload_time DESC")
                return cur.fetchall()
        finally:
            conn.close()
