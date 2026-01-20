import React from 'react';
import TaskForm from '../components/TaskForm';

const TaskPage = ({ onTaskSaved }) => {
    return (
        <div>
            <TaskForm onTaskSaved={onTaskSaved} />
        </div>
    );
};

export default TaskPage;
