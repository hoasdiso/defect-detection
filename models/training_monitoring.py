from models.db import get_connection

class TrainingMonitoring:
    def __init__(self, id=None, task_name=None, current_epoch=0, loss=None,
                 accuracy=None, learning_rate=None, status='running',
                 start_time=None, update_time=None, gpu_usage=None,
                 memory_usage=None, refresh_interval=5):
        self.id = id
        self.task_name = task_name
        self.current_epoch = current_epoch
        self.loss = loss
        self.accuracy = accuracy
        self.learning_rate = learning_rate
        self.status = status
        self.start_time = start_time
        self.update_time = update_time
        self.gpu_usage = gpu_usage
        self.memory_usage = memory_usage
        self.refresh_interval = refresh_interval

class TrainingMonitoringDAO:
    def create(self, obj):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                sql = """INSERT INTO training_monitoring
                    (task_name, current_epoch, loss, accuracy, learning_rate,
                     status, gpu_usage, memory_usage, refresh_interval)
                    VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)"""
                cur.execute(sql, (obj.task_name, obj.current_epoch, obj.loss, obj.accuracy,
                    obj.learning_rate, obj.status, obj.gpu_usage, obj.memory_usage, obj.refresh_interval))
                return cur.lastrowid
        finally:
            conn.close()

    def get_by_id(self, id):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM training_monitoring WHERE id=%s", (id,))
                return cur.fetchone()
        finally:
            conn.close()

    def update(self, id, data):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                fields = ', '.join(f"{k}=%s" for k in data)
                sql = f"UPDATE training_monitoring SET {fields} WHERE id=%s"
                cur.execute(sql, list(data.values()) + [id])
        finally:
            conn.close()

    def delete(self, id):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("DELETE FROM training_monitoring WHERE id=%s", (id,))
        finally:
            conn.close()

    def list_all(self):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM training_monitoring ORDER BY update_time DESC")
                return cur.fetchall()
        finally:
            conn.close()

    def get_by_task(self, task_name):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM training_monitoring WHERE task_name=%s ORDER BY update_time DESC LIMIT 1", (task_name,))
                return cur.fetchone()
        finally:
            conn.close()
