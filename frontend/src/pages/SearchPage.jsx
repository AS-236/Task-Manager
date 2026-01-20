import React, { useState } from 'react';
import SearchBar from '../components/SearchBar';
import TaskList from '../components/TaskList';
import api from '../api';

const SearchPage = () => {
    const [tasks, setTasks] = useState([]);
    const [hasSearched, setHasSearched] = useState(false);

    const handleSearch = async (query) => {
        if (!query.trim()) {
            setTasks([]);
            setHasSearched(false);
            return;
        }

        try {
            const response = await api.get(`/tasks/search/?q=${query}`);
            setTasks(response.data);
            setHasSearched(true);
        } catch (error) {
            console.error("Error searching tasks:", error);
        }
    };

    const handleTaskDeleted = () => {
        setTasks([]);
        setHasSearched(false);
    };

    return (
        <div>
            <h2>Search Tasks</h2>
            <SearchBar onSearch={handleSearch} />

            {hasSearched && tasks.length === 0 ? (
                <div className="empty-state">
                    <p>No tasks found matching your search.</p>
                </div>
            ) : (
                <TaskList tasks={tasks} onTaskDeleted={handleTaskDeleted} />
            )}
        </div>
    );
};

export default SearchPage;
