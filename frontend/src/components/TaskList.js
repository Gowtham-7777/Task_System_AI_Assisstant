import React from "react";
import TaskItem from "./TaskItem";
import "./TaskList.css";

function TaskList({ tasks, onStateChange, onDeleteTask }) {
  if (!tasks || tasks.length === 0) {
    return (
      <div className="empty-state">
        <p>📭 No tasks yet. Create one to get started!</p>
      </div>
    );
  }

  // Group tasks by state
  const groupedTasks = {
    "Not Started": tasks.filter((t) => t.state === "Not Started"),
    "In Progress": tasks.filter((t) => t.state === "In Progress"),
    Completed: tasks.filter((t) => t.state === "Completed"),
  };

  return (
    <div className="task-list">
      {Object.entries(groupedTasks).map(([state, stateTasks]) => (
        <div key={state} className="task-group">
          <h4
            className={`group-title state-${state.toLowerCase().replace(" ", "-")}`}
          >
            {state} ({stateTasks.length})
          </h4>
          <div className="tasks">
            {stateTasks.map((task) => (
              <TaskItem
                key={task.id}
                task={task}
                onStateChange={onStateChange}
                onDeleteTask={onDeleteTask}
              />
            ))}
          </div>
        </div>
      ))}
    </div>
  );
}

export default TaskList;
