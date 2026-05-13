from models.db import get_connection

class DatasetDivision:
    def __init__(self, id=None, dataset_name='', division_ratio='7:2:1',
                 sample_count=0, status='pending', division_time=None,
                 train_path=None, val_path=None, test_path=None,
                 operator=None, update_time=None):
        self.id = id
        self.dataset_name = dataset_name
        self.division_ratio = division_ratio
        self.sample_count = sample_count
        self.status = status
        self.division_time = division_time
        self.train_path = train_path
        self.val_path = val_path
        self.test_path = test_path
        self.operator = operator
        self.update_time = update_time

class DatasetDivisionDAO:
    def create(self, obj):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                sql = """INSERT INTO dataset_division
                    (dataset_name, division_ratio, sample_count, status,
                     train_path, val_path, test_path, operator)
                    VALUES (%s,%s,%s,%s,%s,%s,%s,%s)"""
                cur.execute(sql, (obj.dataset_name, obj.division_ratio, obj.sample_count,
                    obj.status, obj.train_path, obj.val_path, obj.test_path, obj.operator))
                return cur.lastrowid
        finally:
            conn.close()

    def read(self, id):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM dataset_division WHERE id=%s", (id,))
                return cur.fetchone()
        finally:
            conn.close()

    def update(self, id, data):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                fields = ', '.join(f"{k}=%s" for k in data)
                sql = f"UPDATE dataset_division SET {fields} WHERE id=%s"
                cur.execute(sql, list(data.values()) + [id])
        finally:
            conn.close()

    def delete(self, id):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("DELETE FROM dataset_division WHERE id=%s", (id,))
        finally:
            conn.close()

    def list_all(self):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM dataset_division ORDER BY division_time DESC")
                return cur.fetchall()
        finally:
            conn.close()
