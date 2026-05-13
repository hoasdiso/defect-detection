from models.db import get_connection

class TrainingParameters:
    def __init__(self, id=None, batch_size=16, epochs=100, warmup_epochs=3,
                 early_stop_patience=50, lr_strategy='cosine', initial_lr=0.01,
                 weight_decay=0.0005, gradient_clip=10.0, mixed_precision=1,
                 device_type='cuda', created_time=None):
        self.id = id
        self.batch_size = batch_size
        self.epochs = epochs
        self.warmup_epochs = warmup_epochs
        self.early_stop_patience = early_stop_patience
        self.lr_strategy = lr_strategy
        self.initial_lr = initial_lr
        self.weight_decay = weight_decay
        self.gradient_clip = gradient_clip
        self.mixed_precision = mixed_precision
        self.device_type = device_type
        self.created_time = created_time

class TrainingParametersDAO:
    def create(self, obj):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                sql = """INSERT INTO training_parameters
                    (batch_size, epochs, warmup_epochs, early_stop_patience,
                     lr_strategy, initial_lr, weight_decay, gradient_clip,
                     mixed_precision, device_type)
                    VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)"""
                cur.execute(sql, (obj.batch_size, obj.epochs, obj.warmup_epochs,
                    obj.early_stop_patience, obj.lr_strategy, obj.initial_lr,
                    obj.weight_decay, obj.gradient_clip, obj.mixed_precision, obj.device_type))
                return cur.lastrowid
        finally:
            conn.close()

    def get_by_id(self, id):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM training_parameters WHERE id=%s", (id,))
                return cur.fetchone()
        finally:
            conn.close()

    def update(self, id, data):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                fields = ', '.join(f"{k}=%s" for k in data)
                sql = f"UPDATE training_parameters SET {fields} WHERE id=%s"
                cur.execute(sql, list(data.values()) + [id])
        finally:
            conn.close()

    def delete(self, id):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("DELETE FROM training_parameters WHERE id=%s", (id,))
        finally:
            conn.close()

    def list_all(self):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM training_parameters ORDER BY created_time DESC")
                return cur.fetchall()
        finally:
            conn.close()
