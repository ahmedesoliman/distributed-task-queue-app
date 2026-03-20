"""
Task Worker Process
Processes jobs from the queue
"""
import redis
from rq import Worker, Queue
import os
from dotenv import load_dotenv

load_dotenv()

# Redis connection
redis_conn = redis.Redis(
    host=os.getenv("REDIS_HOST", "localhost"),
    port=int(os.getenv("REDIS_PORT", 6379)),
    decode_responses=True
)

# Create queue and worker
q = Queue(connection=redis_conn)
worker = Worker([q], connection=redis_conn)

if __name__ == "__main__":
    print("Starting task worker...")
    worker.work()
