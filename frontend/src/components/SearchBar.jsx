import React, { useState } from 'react';

const SearchBar = ({ onSearch }) => {
    const [query, setQuery] = useState('');

    const handleChange = (e) => {
        setQuery(e.target.value);
        if (e.target.value === '') {
            onSearch('');
        }
    };

    const handleSubmit = (e) => {
        e.preventDefault();
        onSearch(query);
    };

    const handleClear = () => {
        setQuery('');
        onSearch('');
    };

    return (
        <div className="search-bar">
            <form onSubmit={handleSubmit}>
                <div className="form-group">
                    <input
                        type="text"
                        placeholder="Search tasks by title..."
                        value={query}
                        onChange={handleChange}
                    />
                </div>
                <button type="submit">Search</button>
                {query && (
                    <button type="button" onClick={handleClear} className="cancel-btn">
                        Clear
                    </button>
                )}
            </form>
        </div>
    );
};

export default SearchBar;
