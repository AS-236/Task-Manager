import React, { useState } from 'react';
import { AuthContext } from './AuthContext';

export const AuthProvider = ({ children }) => {
    const [token, setToken] = useState(() => localStorage.getItem('token'));
    const [user, setUser] = useState(() => {
        const storedToken = localStorage.getItem('token');
        return storedToken ? { username: "Logged In User" } : null;
    });

    const login = (newToken) => {
        setToken(newToken);
        localStorage.setItem('token', newToken);
        setUser({ username: "Logged In User" });
    };

    const logout = () => {
        setToken(null);
        setUser(null);
        localStorage.removeItem('token');
    };

    return (
        <AuthContext.Provider value={{ user, token, login, logout }}>
            {children}
        </AuthContext.Provider>
    );
};
