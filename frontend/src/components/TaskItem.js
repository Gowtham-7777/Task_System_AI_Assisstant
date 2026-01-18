import React, { useState } from "react";
import "./TaskItem.css";

function TaskItem({ task, onStateChange, onDeleteTask }) {
  const [isDeleting, setIsDeleting] = useState(false);
  const [isTransitioning, setIsTransitioning] = useState(false);

  const handleStateChange = async (newState) => {
    setIsTransitioning(true);
    try {
      await onStateChange(task.id, newState);
    } finally {
      setIsTransitioning(false);
    }
  };

  const handleDelete = async () => {
    setIsDeleting(true);
    try {
      await onDeleteTask(task.id);
    } finally {
      setIsDeleting(false);
    }
  };

  const stateIcon = {
    "Not Started": "🔴",
    "In Progress": "🟡",
    Completed: "🟢",
  };

  const createdDate = new Date(task.created_at).toLocaleDateString();

  return (
    <div
      className={`task-item state-${task.state.toLowerCase().replace(" ", "-")}`}
    >
      <div className="task-header">
        <div className="task-info">
          <h4>
            {stateIcon[task.state]} {task.title}
          </h4>
          <p className="task-date">Created: {createdDate}</p>
          {task.description && (
            <p className="task-description">{task.description}</p>
          )}
        </div>
        <button
          className="btn-delete"
          onClick={handleDelete}
          disabled={isDeleting || isTransitioning}
          title="Delete task"
        >
          🗑️
        </button>
      </div>

      {task.valid_next_states && task.valid_next_states.length > 0 && (
        <div className="task-actions">
          {task.valid_next_states.map((nextState) => (
            <button
              key={nextState}
              className="btn-transition"
              onClick={() => handleStateChange(nextState)}
              disabled={isTransitioning || isDeleting}
            >
              Move to {nextState}
            </button>
          ))}
        </div>
      )}
    </div>
  );
}

export default TaskItem;
