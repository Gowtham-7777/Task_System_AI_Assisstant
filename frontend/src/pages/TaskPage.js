import React, { useState, useEffect, useCallback } from "react";
import { taskAPI } from "../api";
import TaskList from "../components/TaskList";
import TaskForm from "../components/TaskForm";
import AIAssistant from "../components/AIAssistant";
import "./TaskPage.css";

function TaskPage({ onLogout }) {
  const [tasks, setTasks] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [filter, setFilter] = useState("all");
  const [showAI, setShowAI] = useState(false);

  const fetchTasks = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      const response =
        filter === "all"
          ? await taskAPI.getTasks()
          : await taskAPI.getTasksByState(filter);
      setTasks(response.data);
    } catch (err) {
      setError("Failed to load tasks. Please try again.");
      console.error(err);
    } finally {
      setLoading(false);
    }
  }, [filter]);

  useEffect(() => {
    fetchTasks();
  }, [fetchTasks]);

  const handleAddTask = async (title, description) => {
    try {
      await taskAPI.createTask(title, description);
      await fetchTasks();
    } catch (err) {
      setError("Failed to create task");
      console.error(err);
    }
  };

  const handleStateChange = async (taskId, newState) => {
    try {
      await taskAPI.transitionState(taskId, newState);
      await fetchTasks();
    } catch (err) {
      setError("Failed to update task state");
      console.error(err);
    }
  };

  const handleDeleteTask = async (taskId) => {
    if (window.confirm("Are you sure you want to delete this task?")) {
      try {
        await taskAPI.deleteTask(taskId);
        await fetchTasks();
      } catch (err) {
        setError("Failed to delete task");
        console.error(err);
      }
    }
  };

  const handleAICommand = async (command) => {
    try {
      await fetchTasks();
      setShowAI(false);
    } catch (err) {
      console.error("Failed to execute AI command", err);
    }
  };

  return (
    <div className="task-page">
      <header className="page-header">
        <div className="header-content">
          <h1>📋 Task Manager</h1>
          <button className="btn-logout" onClick={onLogout}>
            Logout
          </button>
        </div>
      </header>

      <div className="page-container">
        <div className="main-content">
          {error && <div className="alert alert-error">{error}</div>}

          <div className="task-controls">
            <TaskForm onAddTask={handleAddTask} />

            <div className="filter-controls">
              <label htmlFor="filter">Filter:</label>
              <select
                id="filter"
                value={filter}
                onChange={(e) => setFilter(e.target.value)}
              >
                <option value="all">All Tasks</option>
                <option value="Not Started">Not Started</option>
                <option value="In Progress">In Progress</option>
                <option value="Completed">Completed</option>
              </select>
            </div>
          </div>

          {loading ? (
            <div className="loading">Loading tasks...</div>
          ) : (
            <TaskList
              tasks={tasks}
              onStateChange={handleStateChange}
              onDeleteTask={handleDeleteTask}
            />
          )}
        </div>

        <aside className="ai-sidebar">
          <button className="btn-ai-toggle" onClick={() => setShowAI(!showAI)}>
            {showAI ? "✕ Close AI" : "🤖 AI Assistant"}
          </button>

          {showAI && <AIAssistant onCommandExecuted={handleAICommand} />}
        </aside>
      </div>
    </div>
  );
}

export default TaskPage;
