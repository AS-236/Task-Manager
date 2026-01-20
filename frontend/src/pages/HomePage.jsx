import React, { useState, useEffect, useCallback } from 'react';
import api from '../api';
import TaskList from '../components/TaskList';

const HomePage = () => {
    const [tasks, setTasks] = useState([]);

    const fetchTasks = useCallback(async () => {
        try {
            const response = await api.get('/tasks/');
            setTasks(response.data);
        } catch (error) {
            console.error("Error fetching tasks:", error);
        }
    }, []);

    useEffect(() => {
        const loadTasks = async () => {
            await fetchTasks();
        };
        loadTasks();
    }, [fetchTasks]);

    const handleTaskDeleted = () => {
        fetchTasks();
    };

    return (
        <div>
            <h2>Task List</h2>
            <TaskList
                tasks={tasks}
                onTaskDeleted={handleTaskDeleted}
            />
        </div>
    );
};

export default HomePage;
