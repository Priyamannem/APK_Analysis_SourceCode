import { useState, useEffect } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { Shield, RefreshCw, AlertCircle } from 'lucide-react';
import UploadZone from './components/UploadZone';
import AnalysisTable from './components/AnalysisTable';
import ReportModal from './components/ReportModal';
import { getAnalyses, deleteAnalysis, getHealth } from './services/api';

function App() {
    const [selectedAnalysis, setSelectedAnalysis] = useState(null);
    const [showUpload, setShowUpload] = useState(true);
    const queryClient = useQueryClient();

    // Fetch analyses (poll every 5 seconds for live updates)
    const { data: analysesData, isLoading, error, refetch } = useQuery({
        queryKey: ['analyses'],
        queryFn: getAnalyses,
        refetchInterval: 5000, // Reduced from 3s to 5s to lower server load
    });

    // Health check (only on mount, no polling)
    const { data: healthData } = useQuery({
        queryKey: ['health'],
        queryFn: getHealth,
        staleTime: Infinity, // Never consider stale
        cacheTime: Infinity, // Keep in cache forever
        refetchOnMount: true, // Only check on component mount
        refetchOnWindowFocus: false, // Don't check when window regains focus
    });

    // Delete mutation
    const deleteMutation = useMutation({
        mutationFn: deleteAnalysis,
        onSuccess: () => {
            queryClient.invalidateQueries(['analyses']);
        },
    });

    const handleUploadSuccess = (result) => {
        setShowUpload(false);
        queryClient.invalidateQueries(['analyses']);
    };

    const handleDelete = async (id) => {
        if (confirm('Are you sure you want to delete this analysis?')) {
            await deleteMutation.mutateAsync(id);
        }
    };

    const analyses = analysesData?.analyses || [];
    const hasAnalyses = analyses.length > 0;

    return (
        <div className="min-h-screen bg-dark-bg">
            {/* Header */}
            <header className="bg-gradient-to-r from-blue-600 to-purple-600 shadow-lg">
                <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
                    <div className="flex items-center justify-between">
                        <div className="flex items-center gap-3">
                            <Shield className="w-10 h-10 text-white" />
                            <div>
                                <h1 className="text-3xl font-bold text-white">
                                    APK Malware Analysis Platform
                                </h1>
                                <p className="text-blue-100 text-sm">
                                    Professional Security & Intelligence Dashboard
                                </p>
                            </div>
                        </div>

                        {healthData && (
                            <div className="flex items-center gap-2 bg-white/10 backdrop-blur-sm rounded-lg px-4 py-2">
                                <div className={`w-2 h-2 rounded-full ${healthData.all_tools_available ? 'bg-green-400' : 'bg-yellow-400'
                                    } animate-pulse`} />
                                <span className="text-white text-sm font-medium">
                                    {healthData.all_tools_available ? 'All Systems Ready' : 'Setup Required'}
                                </span>
                            </div>
                        )}
                    </div>
                </div>
            </header>

            {/* Main Content */}
            <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
                {/* Tools Warning */}
                {healthData && !healthData.all_tools_available && (
                    <div className="mb-6 p-4 bg-yellow-500/10 border border-yellow-500/30 rounded-lg flex items-start gap-3">
                        <AlertCircle className="w-5 h-5 text-yellow-400 flex-shrink-0 mt-0.5" />
                        <div>
                            <h3 className="font-semibold text-yellow-400 mb-1">Setup Required</h3>
                            <p className="text-sm text-yellow-300/80">
                                Some analysis tools are missing. Please run <code className="bg-black/20 px-2 py-1 rounded">download_tools.bat</code> to install required tools.
                            </p>
                        </div>
                    </div>
                )}

                {/* Upload Section */}
                {showUpload && (
                    <div className="mb-8 animate-fade-in">
                        <h2 className="text-2xl font-bold mb-4 flex items-center gap-2">
                            <span className="bg-gradient-to-r from-blue-400 to-purple-400 bg-clip-text text-transparent">
                                New Analysis
                            </span>
                        </h2>
                        <UploadZone onUploadSuccess={handleUploadSuccess} />
                    </div>
                )}

                {/* Analyses Section */}
                <div className="animate-slide-up">
                    <div className="flex items-center justify-between mb-4">
                        <h2 className="text-2xl font-bold flex items-center gap-2">
                            <span className="bg-gradient-to-r from-blue-400 to-purple-400 bg-clip-text text-transparent">
                                Analysis History
                            </span>
                            {analysesData && (
                                <span className="text-sm font-normal text-gray-400">
                                    ({analysesData.total} total)
                                </span>
                            )}
                        </h2>

                        <div className="flex gap-2">
                            {hasAnalyses && !showUpload && (
                                <button
                                    onClick={() => setShowUpload(true)}
                                    className="btn-secondary"
                                >
                                    + New Analysis
                                </button>
                            )}
                            <button
                                onClick={() => refetch()}
                                className="btn-secondary"
                                disabled={isLoading}
                            >
                                <RefreshCw className={`w-4 h-4 ${isLoading ? 'animate-spin' : ''}`} />
                            </button>
                        </div>
                    </div>

                    {error && (
                        <div className="card bg-red-500/10 border-red-500/30 text-red-400 text-center py-8">
                            <AlertCircle className="w-12 h-12 mx-auto mb-2" />
                            <p>Failed to load analyses</p>
                            <p className="text-sm text-gray-500 mt-1">{error.message}</p>
                        </div>
                    )}

                    {!error && (
                        <AnalysisTable
                            analyses={analyses}
                            onView={(analysis) => setSelectedAnalysis(analysis)}
                            onDelete={handleDelete}
                        />
                    )}
                </div>
            </main>

            {/* Report Modal */}
            {selectedAnalysis && (
                <ReportModal
                    analysisId={selectedAnalysis.id}
                    onClose={() => setSelectedAnalysis(null)}
                />
            )}

            {/* Footer */}
            <footer className="mt-16 py-6 border-t border-dark-border">
                <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 text-center text-gray-500 text-sm">
                    <p>APK Malware Analysis Platform v1.0.0</p>
                    <p className="mt-1">Professional Static Analysis & Security Intelligence</p>
                </div>
            </footer>
        </div>
    );
}

export default App;
