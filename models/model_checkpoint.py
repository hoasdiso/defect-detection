from models.db import get_connection

class ModelCheckpoint:
    def __init__(self, id=None, training_task_id=None, epoch=None, file_path=None,
                 file_size=None, created_time=None, model_status='saved',
                 is_best_model=0, val_accuracy=None, loss=None, training_time=None):
        self.id = id
        self.training_task_id = training_task_id
        self.epoch = epoch
        self.file_path = file_path
        self.file_size = file_size
        self.created_time = created_time
        self.model_status = model_status
        self.is_best_model = is_best_model
        self.val_accuracy = val_accuracy
        self.loss = loss
        self.training_time = training_time

class ModelCheckpointDAO:
    def create(self, obj):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                sql = """INSERT INTO model_checkpoint
                    (training_task_id, epoch, file_path, file_size, model_status,
                     is_best_model, val_accuracy, loss, training_time)
                    VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)"""
                cur.execute(sql, (obj.training_task_id, obj.epoch, obj.file_path, obj.file_size,
                    obj.model_status, obj.is_best_model, obj.val_accuracy, obj.loss, obj.training_time))
                return cur.lastrowid
        finally:
            conn.close()

    def get_by_id(self, id):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM model_checkpoint WHERE id=%s", (id,))
                return cur.fetchone()
        finally:
            conn.close()

    def update(self, id, data):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                fields = ', '.join(f"{k}=%s" for k in data)
                sql = f"UPDATE model_checkpoint SET {fields} WHERE id=%s"
                cur.execute(sql, list(data.values()) + [id])
        finally:
            conn.close()

    def delete(self, id):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("DELETE FROM model_checkpoint WHERE id=%s", (id,))
        finally:
            conn.close()

    def list_all(self):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM model_checkpoint ORDER BY created_time DESC")
                return cur.fetchall()
        finally:
            conn.close()
