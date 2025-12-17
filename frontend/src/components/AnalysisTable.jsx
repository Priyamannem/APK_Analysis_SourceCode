import { formatDistanceToNow } from 'date-fns';
import { Eye, Trash2, Download, AlertTriangle, FileText, Clock } from 'lucide-react';

const getRiskBadge = (riskLevel) => {
    const badges = {
        CRITICAL: <span className="badge-critical">CRITICAL</span>,
        HIGH: <span className="badge-high">HIGH</span>,
        MEDIUM: <span className="badge-medium">MEDIUM</span>,
        LOW: <span className="badge-low">LOW</span>,
        unknown: <span className="badge bg-gray-500/20 text-gray-400">PENDING</span>,
    };
    return badges[riskLevel] || badges.unknown;
};

const getStatusBadge = (status) => {
    const badges = {
        completed: <span className="badge bg-green-500/20 text-green-400">✓ Completed</span>,
        processing: <span className="badge bg-blue-500/20 text-blue-400">⟳ Processing</span>,
        pending: <span className="badge bg-gray-500/20 text-gray-400">⏱ Pending</span>,
        error: <span className="badge bg-red-500/20 text-red-400">✗ Error</span>,
    };
    return badges[status] || badges.pending;
};

export default function AnalysisTable({ analyses, onView, onDelete }) {
    if (!analyses || analyses.length === 0) {
        return (
            <div className="card text-center py-12">
                <FileText className="w-16 h-16 text-gray-600 mx-auto mb-4" />
                <p className="text-gray-400 text-lg">No analyses yet</p>
                <p className="text-gray-500 text-sm mt-2">Upload an APK file to get started</p>
            </div>
        );
    }

    return (
        <div className="card overflow-hidden p-0">
            <div className="overflow-x-auto">
                <table className="w-full">
                    <thead>
                        <tr className="border-b border-dark-border bg-dark-bg/50">
                            <th className="text-left px-6 py-4 text-sm font-semibold text-gray-400">App Info</th>
                            <th className="text-left px-6 py-4 text-sm font-semibold text-gray-400">Status</th>
                            <th className="text-left px-6 py-4 text-sm font-semibold text-gray-400">Risk</th>
                            <th className="text-left px-6 py-4 text-sm font-semibold text-gray-400">Score</th>
                            <th className="text-left px-6 py-4 text-sm font-semibold text-gray-400">Date</th>
                            <th className="text-right px-6 py-4 text-sm font-semibold text-gray-400">Actions</th>
                        </tr>
                    </thead>
                    <tbody className="divide-y divide-dark-border">
                        {analyses.map((analysis) => (
                            <tr
                                key={analysis.id}
                                className="hover:bg-dark-elevated/50 transition-colors"
                            >
                                <td className="px-6 py-4">
                                    <div>
                                        <div className="font-semibold text-gray-100">
                                            {analysis.app_name || analysis.package_name || 'Unknown App'}
                                        </div>
                                        <div className="text-sm text-gray-400 truncate max-w-xs">
                                            {analysis.filename}
                                        </div>
                                    </div>
                                </td>

                                <td className="px-6 py-4">
                                    {getStatusBadge(analysis.status)}
                                    {analysis.status === 'processing' && (
                                        <div className="mt-2 w-32 h-1.5 bg-dark-bg rounded-full overflow-hidden">
                                            <div
                                                className="h-full bg-blue-500 transition-all duration-300"
                                                style={{ width: `${analysis.progress || 0}%` }}
                                            />
                                        </div>
                                    )}
                                </td>

                                <td className="px-6 py-4">
                                    {getRiskBadge(analysis.risk_level)}
                                </td>

                                <td className="px-6 py-4">
                                    <div className="flex items-center gap-2">
                                        <span className={`text-lg font-bold ${analysis.risk_score >= 80 ? 'text-red-400' :
                                                analysis.risk_score >= 60 ? 'text-orange-400' :
                                                    analysis.risk_score >= 40 ? 'text-yellow-400' :
                                                        'text-green-400'
                                            }`}>
                                            {analysis.risk_score || 0}
                                        </span>
                                        <span className="text-gray-500 text-sm">/100</span>
                                    </div>
                                </td>

                                <td className="px-6 py-4 text-sm text-gray-400">
                                    <div className="flex items-center gap-1">
                                        <Clock className="w-4 h-4" />
                                        {formatDistanceToNow(new Date(analysis.created_at), { addSuffix: true })}
                                    </div>
                                </td>

                                <td className="px-6 py-4">
                                    <div className="flex items-center justify-end gap-2">
                                        <button
                                            onClick={() => onView(analysis)}
                                            className="p-2 hover:bg-blue-500/20 rounded-lg transition-colors group"
                                            title="View Details"
                                        >
                                            <Eye className="w-5 h-5 text-gray-400 group-hover:text-blue-400" />
                                        </button>

                                        {analysis.status === 'completed' && (
                                            <a
                                                href={`/api/analysis/${analysis.id}/download/json`}
                                                download
                                                className="p-2 hover:bg-green-500/20 rounded-lg transition-colors group"
                                                title="Download Report"
                                            >
                                                <Download className="w-5 h-5 text-gray-400 group-hover:text-green-400" />
                                            </a>
                                        )}

                                        <button
                                            onClick={() => onDelete(analysis.id)}
                                            className="p-2 hover:bg-red-500/20 rounded-lg transition-colors group"
                                            title="Delete"
                                        >
                                            <Trash2 className="w-5 h-5 text-gray-400 group-hover:text-red-400" />
                                        </button>
                                    </div>
                                </td>
                            </tr>
                        ))}
                    </tbody>
                </table>
            </div>
        </div>
    );
}
