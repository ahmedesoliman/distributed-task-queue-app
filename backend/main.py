"""
Distributed Task Queue - FastAPI Backend
Task management with Redis + RQ
"""
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import redis
from rq import Queue
import os
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="Distributed Task Queue", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Redis connection
redis_conn = redis.Redis(
    host=os.getenv("REDIS_HOST", "localhost"),
    port=int(os.getenv("REDIS_PORT", 6379)),
    decode_responses=True
)

# RQ Queue
task_queue = Queue(connection=redis_conn)


# Pydantic Models
class TaskRequest(BaseModel):
    task_name: str
    arguments: Optional[dict] = None
    priority: Optional[str] = "medium"


class TaskResponse(BaseModel):
    task_id: str
    status: str
    task_name: str


class TaskStatus(BaseModel):
    task_id: str
    status: str
    result: Optional[str] = None
    error: Optional[str] = None


# Dummy task functions
def send_email(recipient: str, subject: str):
    """Simulated email task"""
    return f"Email sent to {recipient}: {subject}"


def process_image(image_path: str, operation: str):
    """Simulated image processing task"""
    return f"Image {image_path} processed with {operation}"


def export_data(format: str, count: int):
    """Simulated data export task"""
    return f"Exported {count} records in {format} format"


# Task registry
TASK_REGISTRY = {
    "send_email": send_email,
    "process_image": process_image,
    "export_data": export_data,
}


# Routes
@app.get("/")
async def root():
    return {
        "name": "Distributed Task Queue",
        "version": "1.0.0",
        "endpoints": ["/tasks", "/tasks/{task_id}", "/workers", "/stats"]
    }


@app.post("/tasks", response_model=TaskResponse)
async def submit_task(request: TaskRequest):
    """Submit a new task to the queue"""
    if request.task_name not in TASK_REGISTRY:
        raise HTTPException(status_code=400, detail=f"Unknown task: {request.task_name}")
    
    task_func = TASK_REGISTRY[request.task_name]
    args = request.arguments or {}
    
    job = task_queue.enqueue(task_func, **args)
    
    return TaskResponse(
        task_id=job.id,
        status=job.get_status(),
        task_name=request.task_name
    )


@app.get("/tasks/{task_id}", response_model=TaskStatus)
async def get_task_status(task_id: str):
    """Get status of a submitted task"""
    job = task_queue.fetch_job(task_id)
    
    if not job:
        raise HTTPException(status_code=404, detail="Task not found")
    
    return TaskStatus(
        task_id=job.id,
        status=job.get_status(),
        result=str(job.result) if job.result else None,
        error=job.exc_info if job.is_failed else None
    )


@app.get("/tasks")
async def list_tasks():
    """List all tasks in queue"""
    job_ids = task_queue.job_ids
    tasks = []
    for job_id in job_ids:
        job = task_queue.fetch_job(job_id)
        if job:
            tasks.append({
                "task_id": job.id,
                "status": job.get_status(),
                "task_name": job.func_name,
            })
    return {"total": len(tasks), "tasks": tasks}


@app.get("/workers")
async def get_workers():
    """Get worker information"""
    try:
        info = redis_conn.info()
        return {
            "redis_connected": True,
            "redis_version": info.get("redis_version"),
            "connected_clients": info.get("connected_clients"),
            "queued_jobs": len(task_queue)
        }
    except:
        return {"redis_connected": False, "queued_jobs": 0}


@app.get("/stats")
async def get_stats():
    """Get queue statistics"""
    finished_job_registry = task_queue.finished_job_registry
    failed_job_registry = task_queue.failed_job_registry
    
    return {
        "queued": len(task_queue),
        "finished": len(finished_job_registry),
        "failed": len(failed_job_registry),
        "total_jobs": len(task_queue) + len(finished_job_registry) + len(failed_job_registry)
    }


@app.delete("/tasks/{task_id}")
async def cancel_task(task_id: str):
    """Cancel a pending task"""
    job = task_queue.fetch_job(task_id)
    if not job:
        raise HTTPException(status_code=404, detail="Task not found")
    
    job.cancel()
    return {"message": "Task cancelled", "task_id": task_id}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
