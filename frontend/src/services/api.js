import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000';

const api = axios.create({
    baseURL: API_BASE_URL,
    headers: {
        'Content-Type': 'application/json',
    },
});

// Upload APK
export const uploadAPK = async (file) => {
    const formData = new FormData();
    formData.append('file', file);

    const response = await api.post('/api/upload', formData, {
        headers: {
            'Content-Type': 'multipart/form-data',
        },
    });

    return response.data;
};

// Get all analyses
export const getAnalyses = async () => {
    const response = await api.get('/api/analyses');
    return response.data;
};

// Get single analysis
export const getAnalysis = async (id) => {
    const response = await api.get(`/api/analysis/${id}`);
    return response.data;
};

// Get full report
export const getFullReport = async (id) => {
    const response = await api.get(`/api/analysis/${id}/report`);
    return response.data;
};

// Delete analysis
export const deleteAnalysis = async (id) => {
    const response = await api.delete(`/api/analysis/${id}`);
    return response.data;
};

// Health check
export const getHealth = async () => {
    const response = await api.get('/api/health');
    return response.data;
};

// Source Code APIs
export const getSourceTree = async (id, maxDepth = 2) => {
    const response = await api.get(`/api/analysis/${id}/source/tree`, {
        params: { max_depth: maxDepth }
    });
    return response.data;
};

export const getSourceFile = async (id, filePath) => {
    const response = await api.get(`/api/analysis/${id}/source/file`, {
        params: { file_path: filePath }
    });
    return response.data;
};

export const searchSource = async (id, query, options = {}) => {
    const response = await api.get(`/api/analysis/${id}/source/search`, {
        params: {
            query,
            case_sensitive: options.caseSensitive || false,
            regex: options.regex || false,
            max_results: options.maxResults || 100
        }
    });
    return response.data;
};

export default api;
