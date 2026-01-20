import React, { useState, useEffect } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import api from '../api';

const TaskForm = ({ onTaskSaved }) => {
    const { id } = useParams();
    const navigate = useNavigate();
    const isEditMode = Boolean(id);

    const [formData, setFormData] = useState({
        title: '',
        description: '',
        due_date: '',
        status: 'Pending',
        remarks: ''
    });
    const [auditInfo, setAuditInfo] = useState(null);

    useEffect(() => {
        if (isEditMode) {
            const fetchTask = async () => {
                try {
                    const response = await api.get(`/tasks/${id}`);
                    const task = response.data;

                    setFormData({
                        title: task.title,
                        description: task.description || '',
                        due_date: task.due_date ? task.due_date.split('T')[0] : '',
                        status: task.status || 'Pending',
                        remarks: task.remarks || ''
                    });
                    setAuditInfo({
                        created_on: task.created_on,
                        created_by_name: task.created_by_name,
                        last_updated_on: task.last_updated_on,
                        last_updated_by_name: task.last_updated_by_name
                    });
                } catch (error) {
                    console.error("Error fetching task details:", error);
                }
            };
            fetchTask();
        }
    }, [id, isEditMode]);

    const handleChange = (e) => {
        const { name, value } = e.target;
        setFormData(prev => ({ ...prev, [name]: value }));
    };

    const handleSubmit = async (e) => {
        e.preventDefault();
        try {
            const payload = {
                ...formData,
                due_date: formData.due_date ? new Date(formData.due_date).toISOString() : null
            };

            if (isEditMode) {
                await api.put(`/tasks/${id}`, payload);
            } else {
                await api.post('/tasks/', payload);
            }
            onTaskSaved();
            navigate('/');
        } catch (error) {
            console.error("Error saving task:", error);
            alert("Failed to save task. See console for details.");
        }
    };

    const handleCancel = () => {
        navigate('/');
    };

    return (
        <form onSubmit={handleSubmit}>
            <h2>{isEditMode ? 'Edit Task' : 'Add New Task'}</h2>

            <div className="form-group">
                <label htmlFor="title">Title *</label>
                <input
                    type="text"
                    id="title"
                    name="title"
                    value={formData.title}
                    onChange={handleChange}
                    placeholder="Enter task title"
                    required
                />
            </div>

            <div className="form-group">
                <label htmlFor="description">Description</label>
                <textarea
                    id="description"
                    name="description"
                    value={formData.description}
                    onChange={handleChange}
                    placeholder="Enter task description (optional)"
                />
            </div>

            <div className="form-group">
                <label htmlFor="due_date">Due Date</label>
                <input
                    type="date"
                    id="due_date"
                    name="due_date"
                    value={formData.due_date}
                    onChange={handleChange}
                />
            </div>

            <div className="form-group">
                <label htmlFor="status">Status</label>
                <select
                    id="status"
                    name="status"
                    value={formData.status}
                    onChange={handleChange}
                >
                    <option value="Pending">Pending</option>
                    <option value="In Progress">In Progress</option>
                    <option value="Completed">Completed</option>
                </select>
            </div>

            <div className="form-group">
                <label htmlFor="remarks">Remarks</label>
                <textarea
                    id="remarks"
                    name="remarks"
                    value={formData.remarks}
                    onChange={handleChange}
                    placeholder="Enter any remarks (optional)"
                />
            </div>

            {isEditMode && auditInfo && (
                <div className="audit-info">
                    <p>Created: {new Date(auditInfo.created_on).toLocaleString()} by {auditInfo.created_by_name || 'System'}</p>
                    {auditInfo.last_updated_on && (
                        <p>Last Updated: {new Date(auditInfo.last_updated_on).toLocaleString()} by {auditInfo.last_updated_by_name || 'System'}</p>
                    )}
                </div>
            )}

            <div className="form-actions">
                <button type="submit">
                    {isEditMode ? 'Update Task' : 'Create Task'}
                </button>
                <button type="button" onClick={handleCancel} className="cancel-btn">
                    Cancel
                </button>
            </div>
        </form>
    );
};

export default TaskForm;
