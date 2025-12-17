import { useState, useCallback } from 'react';
import { Upload, FileType, Shield } from 'lucide-react';
import { uploadAPK } from '../services/api';

export default function UploadZone({ onUploadSuccess }) {
    const [isDragging, setIsDragging] = useState(false);
    const [isUploading, setIsUploading] = useState(false);
    const [uploadProgress, setUploadProgress] = useState(0);
    const [error, setError] = useState(null);

    const handleDragOver = useCallback((e) => {
        e.preventDefault();
        setIsDragging(true);
    }, []);

    const handleDragLeave = useCallback((e) => {
        e.preventDefault();
        setIsDragging(false);
    }, []);

    const handleDrop = useCallback(async (e) => {
        e.preventDefault();
        setIsDragging(false);

        const file = e.dataTransfer.files[0];
        if (file) {
            await uploadFile(file);
        }
    }, []);

    const handleFileInput = useCallback(async (e) => {
        const file = e.target.files[0];
        if (file) {
            await uploadFile(file);
        }
    }, []);

    const uploadFile = async (file) => {
        // Validate file
        if (!file.name.endsWith('.apk')) {
            setError('Please upload a valid APK file');
            return;
        }

        setError(null);
        setIsUploading(true);
        setUploadProgress(0);

        try {
            // Simulate progress
            const progressInterval = setInterval(() => {
                setUploadProgress(prev => Math.min(prev + 10, 90));
            }, 200);

            const result = await uploadAPK(file);

            clearInterval(progressInterval);
            setUploadProgress(100);

            setTimeout(() => {
                setIsUploading(false);
                setUploadProgress(0);

                // Show duplicate message if applicable
                if (result.is_duplicate) {
                    // Show success message but indicate it's a duplicate
                    setError(null);
                    // Toast or notification could go here
                    console.log('Duplicate APK - showing existing analysis');
                }

                onUploadSuccess(result);
            }, 500);

        } catch (err) {
            setError(err.response?.data?.detail || 'Upload failed');
            setIsUploading(false);
            setUploadProgress(0);
        }
    };

    return (
        <div className="w-full max-w-3xl mx-auto">
            <div
                onDragOver={handleDragOver}
                onDragLeave={handleDragLeave}
                onDrop={handleDrop}
                className={`
          relative border-2 border-dashed rounded-2xl p-12 text-center transition-all duration-300
          ${isDragging
                        ? 'border-blue-500 bg-blue-500/10 scale-105'
                        : 'border-dark-border bg-dark-surface hover:border-blue-500/50 hover:bg-dark-elevated'
                    }
          ${isUploading ? 'pointer-events-none opacity-50' : ''}
        `}
            >
                <input
                    type="file"
                    accept=".apk"
                    onChange={handleFileInput}
                    className="hidden"
                    id="file-upload"
                    disabled={isUploading}
                />

                {!isUploading ? (
                    <>
                        <div className="flex flex-col items-center gap-4">
                            <div className="relative">
                                <Shield className="w-20 h-20 text-blue-500 animate-pulse-slow" />
                                <Upload className="w-8 h-8 text-purple-500 absolute -bottom-1 -right-1" />
                            </div>

                            <div>
                                <h3 className="text-2xl font-bold mb-2 bg-gradient-to-r from-blue-400 to-purple-400 bg-clip-text text-transparent">
                                    Drop APK File Here
                                </h3>
                                <p className="text-gray-400 mb-4">
                                    or click to browse
                                </p>
                            </div>

                            <label htmlFor="file-upload" className="btn-primary cursor-pointer">
                                <FileType className="inline-block w-5 h-5 mr-2" />
                                Select APK File
                            </label>

                            <p className="text-sm text-gray-500 mt-4">
                                Maximum file size: 100MB
                            </p>
                        </div>
                    </>
                ) : (
                    <div className="flex flex-col items-center gap-4">
                        <div className="w-16 h-16 border-4 border-blue-500 border-t-transparent rounded-full animate-spin" />
                        <div className="w-full max-w-md">
                            <div className="flex justify-between text-sm mb-2">
                                <span>Uploading...</span>
                                <span>{uploadProgress}%</span>
                            </div>
                            <div className="h-2 bg-dark-bg rounded-full overflow-hidden">
                                <div
                                    className="h-full bg-gradient-to-r from-blue-500 to-purple-500 transition-all duration-300"
                                    style={{ width: `${uploadProgress}%` }}
                                />
                            </div>
                        </div>
                    </div>
                )}
            </div>

            {error && (
                <div className="mt-4 p-4 bg-red-500/10 border border-red-500/30 rounded-lg text-red-400 text-center">
                    {error}
                </div>
            )}
        </div>
    );
}
