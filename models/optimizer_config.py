from models.db import get_connection

class OptimizerConfig:
    def __init__(self, id=None, optimizer_type='Adam', learning_rate=0.01,
                 momentum=0.937, weight_decay=0.0005, gradient_clip=10.0,
                 adaptive_optimization=0, lr_schedule='cosine',
                 warmup_epochs=3, version=None, created_time=None):
        self.id = id
        self.optimizer_type = optimizer_type
        self.learning_rate = learning_rate
        self.momentum = momentum
        self.weight_decay = weight_decay
        self.gradient_clip = gradient_clip
        self.adaptive_optimization = adaptive_optimization
        self.lr_schedule = lr_schedule
        self.warmup_epochs = warmup_epochs
        self.version = version
        self.created_time = created_time

class OptimizerConfigDAO:
    def create(self, obj):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                sql = """INSERT INTO optimizer_config
                    (optimizer_type, learning_rate, momentum, weight_decay,
                     gradient_clip, adaptive_optimization, lr_schedule, warmup_epochs, version)
                    VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)"""
                cur.execute(sql, (obj.optimizer_type, obj.learning_rate, obj.momentum,
                    obj.weight_decay, obj.gradient_clip, obj.adaptive_optimization,
                    obj.lr_schedule, obj.warmup_epochs, obj.version))
                return cur.lastrowid
        finally:
            conn.close()

    def get_by_id(self, id):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM optimizer_config WHERE id=%s", (id,))
                return cur.fetchone()
        finally:
            conn.close()

    def update(self, id, data):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                fields = ', '.join(f"{k}=%s" for k in data)
                sql = f"UPDATE optimizer_config SET {fields} WHERE id=%s"
                cur.execute(sql, list(data.values()) + [id])
        finally:
            conn.close()

    def delete(self, id):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("DELETE FROM optimizer_config WHERE id=%s", (id,))
        finally:
            conn.close()

    def list_all(self):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM optimizer_config ORDER BY created_time DESC")
                return cur.fetchall()
        finally:
            conn.close()
