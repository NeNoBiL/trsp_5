from typing import Dict, List, Optional
from app.schemas import TaskResponse, TaskStatus


class TaskStorage:
    
    def __init__(self):
        self._tasks: Dict[int, TaskResponse] = {}
        self._next_id: int = 1
    
    def create(self, title: str, description: Optional[str], 
               status: TaskStatus, priority: int, owner_id: int) -> TaskResponse:
        task = TaskResponse(
            id=self._next_id,
            title=title,
            description=description,
            status=status,
            priority=priority,
            owner_id=owner_id
        )
        self._tasks[self._next_id] = task
        self._next_id += 1
        return task
    
    def get_all(self, owner_id: int, status: Optional[TaskStatus] = None, 
                min_priority: Optional[int] = None) -> List[TaskResponse]:
        tasks = [t for t in self._tasks.values() if t.owner_id == owner_id]
        if status:
            tasks = [t for t in tasks if t.status == status]
        if min_priority:
            tasks = [t for t in tasks if t.priority >= min_priority]
        return tasks
    
    def get_by_id(self, task_id: int, owner_id: int) -> Optional[TaskResponse]:
        task = self._tasks.get(task_id)
        if task and task.owner_id == owner_id:
            return task
        return None
    
    def update_status(self, task_id: int, owner_id: int, 
                      new_status: TaskStatus) -> Optional[TaskResponse]:
        task = self.get_by_id(task_id, owner_id)
        if task:
            task.status = new_status
            return task
        return None
    
    def delete(self, task_id: int, owner_id: int) -> bool:
        task = self.get_by_id(task_id, owner_id)
        if task:
            del self._tasks[task_id]
            return True
        return False
    
    # Admin methods
    def get_all_tasks(self) -> List[TaskResponse]:
        return list(self._tasks.values())
    
    def delete_any(self, task_id: int) -> bool:
        if task_id in self._tasks:
            del self._tasks[task_id]
            return True
        return False
    
    def get_stats(self) -> dict:
        tasks = list(self._tasks.values())
        by_status = {
            "todo": sum(1 for t in tasks if t.status == TaskStatus.TODO),
            "in_progress": sum(1 for t in tasks if t.status == TaskStatus.IN_PROGRESS),
            "done": sum(1 for t in tasks if t.status == TaskStatus.DONE),
        }
        return {"total_tasks": len(tasks), "by_status": by_status}
    
    def clear(self):
        self._tasks.clear()
        self._next_id = 1


# Global storage instance
storage = TaskStorage()