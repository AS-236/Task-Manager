import React from 'react';
import { useNavigate } from 'react-router-dom';
import api from '../api';

const TaskList = ({ tasks, onTaskDeleted }) => {
    const navigate = useNavigate();

    const handleDelete = async (id) => {
        if (window.confirm("Are you sure you want to delete this task?")) {
            try {
                await api.delete(`/tasks/${id}`);
                onTaskDeleted();
            } catch (error) {
                console.error("Error deleting task:", error);
                alert("Failed to delete task.");
            }
        }
    };

    if (!tasks.length) {
        return (
            <div className="empty-state">
                <p>No tasks found.</p>
            </div>
        );
    }

    return (
        <ul className="task-list">
            {tasks.map(task => (
                <li key={task.id} className="task-item">
                    <div className="task-header">
                        <span className="task-title">{task.title}</span>
                        <span className={`task-status ${task.status.toLowerCase().replace(' ', '-')}`}>
                            {task.status}
                        </span>
                    </div>

                    <div className="task-details">
                        {task.description && <p>{task.description}</p>}

                        <div className="task-meta">
                            {task.due_date && (
                                <p><strong>Due:</strong> {new Date(task.due_date).toLocaleDateString()}</p>
                            )}
                            <p>
                                <strong>Created:</strong> {new Date(task.created_on).toLocaleString()} by {task.created_by_name}
                            </p>
                            {task.last_updated_on && (
                                <p>
                                    <strong>Updated:</strong> {new Date(task.last_updated_on).toLocaleString()} by {task.last_updated_by_name}
                                </p>
                            )}
                        </div>

                        {task.remarks && (
                            <p className="task-remarks">
                                <strong>Remarks:</strong> {task.remarks}
                            </p>
                        )}
                    </div>

                    <div className="task-actions">
                        <button className="edit-btn" onClick={() => navigate(`/edit/${task.id}`)}>
                            Edit
                        </button>
                        <button className="delete-btn" onClick={() => handleDelete(task.id)}>
                            Delete
                        </button>
                    </div>
                </li>
            ))}
        </ul>
    );
};

export default TaskList;
