import React, { useState, useEffect } from "react";
import axios from "axios";
import "./App.css";

const API = "http://localhost:8000";

function App() {
  const [tasks, setTasks] = useState([]);
  const [taskName, setTaskName] = useState("send_email");
  const [taskArgs, setTaskArgs] = useState(
    '{"recipient": "test@example.com", "subject": "Hello"}',
  );
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    fetchTasks();
    const interval = setInterval(fetchTasks, 2000);
    return () => clearInterval(interval);
  }, []);

  const fetchTasks = async () => {
    try {
      const res = await axios.get(`${API}/tasks`);
      setTasks(res.data.tasks || []);
    } catch (err) {
      console.error("Failed to fetch tasks:", err);
    }
  };

  const submitTask = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      const res = await axios.post(`${API}/tasks`, {
        task_name: taskName,
        arguments: JSON.parse(taskArgs),
      });
      alert(`Task submitted: ${res.data.task_id}`);
      fetchTasks();
    } catch (err) {
      alert("Failed to submit task: " + err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="container">
      <h1>Distributed Task Queue</h1>

      <section className="form-section">
        <h2>Submit Task</h2>
        <form onSubmit={submitTask}>
          <div className="form-group">
            <label>Task:</label>
            <select
              value={taskName}
              onChange={(e) => setTaskName(e.target.value)}
            >
              <option>send_email</option>
              <option>process_image</option>
              <option>export_data</option>
            </select>
          </div>

          <div className="form-group">
            <label>Arguments (JSON):</label>
            <textarea
              value={taskArgs}
              onChange={(e) => setTaskArgs(e.target.value)}
              rows="4"
            />
          </div>

          <button type="submit" disabled={loading}>
            {loading ? "Submitting..." : "Submit Task"}
          </button>
        </form>
      </section>

      <section className="tasks-section">
        <h2>Active Tasks ({tasks.length})</h2>
        <div className="tasks-list">
          {tasks.length === 0 ? (
            <p>No tasks</p>
          ) : (
            tasks.map((task) => (
              <div
                key={task.task_id}
                className={`task-item status-${task.status}`}
              >
                <strong>{task.task_name}</strong>
                <p>ID: {task.task_id}</p>
                <p>
                  Status:{" "}
                  <span className={`badge ${task.status}`}>{task.status}</span>
                </p>
              </div>
            ))
          )}
        </div>
      </section>
    </div>
  );
}

export default App;
