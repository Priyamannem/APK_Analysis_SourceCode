import { useState, useEffect } from 'react';
import { X, Shield, Key, Globe, Package, FileCode, TrendingUp, Download, Search, Folder, File, ChevronRight, ChevronDown, Image } from 'lucide-react';
import { getFullReport, searchSource, getSourceTree, getSourceFile } from '../services/api';

export default function ReportModal({ analysisId, onClose }) {
    const [report, setReport] = useState(null);
    const [loading, setLoading] = useState(true);
    const [activeTab, setActiveTab] = useState('summary');

    useEffect(() => {
        loadReport();
    }, [analysisId]);

    const loadReport = async () => {
        try {
            const data = await getFullReport(analysisId);
            setReport(data);
        } catch (error) {
            console.error('Failed to load report:', error);
        } finally {
            setLoading(false);
        }
    };

    if (loading) {
        return (
            <div className="fixed inset-0 bg-black/70 backdrop-blur-sm z-50 flex items-center justify-center">
                <div className="card">
                    <div className="w-16 h-16 border-4 border-blue-500 border-t-transparent rounded-full animate-spin mx-auto" />
                    <p className="text-gray-400 mt-4">Loading report...</p>
                </div>
            </div>
        );
    }

    if (!report) {
        return null;
    }

    const tabs = [
        { id: 'summary', label: 'Summary', icon: TrendingUp },
        { id: 'permissions', label: 'Permissions', icon: Shield },
        { id: 'secrets', label: 'Secrets', icon: Key },
        { id: 'networking', label: 'Network', icon: Globe },
        { id: 'libraries', label: 'Libraries', icon: Package },
        { id: 'resources', label: 'Resources', icon: Image },
        { id: 'source', label: 'Source Code', icon: FileCode },
    ];

    return (
        <div className="fixed inset-0 bg-black/70 backdrop-blur-sm z-50 overflow-y-auto p-4">
            <div className="max-w-6xl mx-auto my-8">
                <div className="card">
                    {/* Header */}
                    <div className="flex items-start justify-between mb-6 pb-6 border-b border-dark-border">
                        <div>
                            <h2 className="text-3xl font-bold mb-2 bg-gradient-to-r from-blue-400 to-purple-400 bg-clip-text text-transparent">
                                Security Analysis Report
                            </h2>
                            <p className="text-gray-400">{report.app_name || report.package_name}</p>
                            <p className="text-sm text-gray-500">{report.filename}</p>
                        </div>
                        <button
                            onClick={onClose}
                            className="p-2 hover:bg-red-500/20 rounded-lg transition-colors"
                        >
                            <X className="w-6 h-6 text-gray-400 hover:text-red-400" />
                        </button>
                    </div>

                    {/* Warning if processing */}
                    {report.status !== 'completed' && (
                        <div className="mb-6 p-4 bg-blue-500/10 border border-blue-500/30 rounded-lg flex items-center gap-3">
                            <div className="w-5 h-5 border-2 border-blue-400 border-t-transparent rounded-full animate-spin" />
                            <div>
                                <h4 className="font-semibold text-blue-400">Analysis in Progress</h4>
                                <p className="text-sm text-gray-400">Some data may be missing until the analysis is complete. (Current progress: {report.progress}%)</p>
                            </div>
                        </div>
                    )}

                    {/* Risk Score */}
                    <div className="mb-8 p-6 rounded-xl bg-gradient-to-r from-blue-500/10 to-purple-500/10 border border-blue-500/20">
                        <div className="flex items-center justify-between">
                            <div>
                                <div className="text-sm text-gray-400 mb-1">Overall Risk Score</div>
                                <div className="flex items-baseline gap-2">
                                    <span className={`text-5xl font-bold ${report.risk_score >= 80 ? 'text-red-400' :
                                        report.risk_score >= 60 ? 'text-orange-400' :
                                            report.risk_score >= 40 ? 'text-yellow-400' :
                                                'text-green-400'
                                        }`}>
                                        {report.risk_score || 0}
                                    </span>
                                    <span className="text-2xl text-gray-500">/100</span>
                                </div>
                            </div>
                            <div className={`px-6 py-3 rounded-full font-bold text-lg ${report.risk_level === 'CRITICAL' ? 'bg-red-500/20 text-red-400 border-2 border-red-500' :
                                report.risk_level === 'HIGH' ? 'bg-orange-500/20 text-orange-400 border-2 border-orange-500' :
                                    report.risk_level === 'MEDIUM' ? 'bg-yellow-500/20 text-yellow-400 border-2 border-yellow-500' :
                                        'bg-green-500/20 text-green-400 border-2 border-green-500'
                                }`}>
                                {report.risk_level || 'UNKNOWN'}
                            </div>
                        </div>
                    </div>

                    {/* Tabs */}
                    <div className="flex gap-2 mb-6 overflow-x-auto pb-2">
                        {tabs.map(tab => {
                            const Icon = tab.icon;
                            return (
                                <button
                                    key={tab.id}
                                    onClick={() => setActiveTab(tab.id)}
                                    className={`flex items-center gap-2 px-4 py-2 rounded-lg font-medium whitespace-nowrap transition-colors ${activeTab === tab.id
                                        ? 'bg-blue-500 text-white'
                                        : 'bg-dark-elevated text-gray-400 hover:text-gray-200'
                                        }`}
                                >
                                    <Icon className="w-4 h-4" />
                                    {tab.label}
                                </button>
                            );
                        })}
                    </div>

                    {/* Tab Content */}
                    <div className="min-h-[400px]">
                        {activeTab === 'summary' && <SummaryTab report={report} />}
                        {activeTab === 'permissions' && <PermissionsTab data={report.permissions} />}
                        {activeTab === 'secrets' && <SecretsTab data={report.secrets} />}
                        {activeTab === 'networking' && <NetworkingTab networking={report.networking} urls={report.urls} ips={report.ips} />}
                        {activeTab === 'libraries' && <LibrariesTab data={report.libraries} />}
                        {activeTab === 'resources' && <ResourcesTab data={report.resources} analysisId={analysisId} />}
                        {activeTab === 'source' && <SourceCodeTab analysisId={analysisId} />}
                    </div>

                    {/* Footer */}
                    <div className="mt-8 pt-6 border-t border-dark-border flex justify-between items-center">
                        <div className="text-sm text-gray-500">
                            Analysis ID: {analysisId} • Completed: {report.completed_at ? new Date(report.completed_at).toLocaleString() : 'Pending'}
                        </div>
                        <div className="flex gap-2">
                            <a
                                href={`/api/analysis/${analysisId}/download/json`}
                                download
                                className={`btn-secondary ${report.status !== 'completed' ? 'opacity-50 pointer-events-none' : ''}`}
                            >
                                <Download className="w-4 h-4 inline mr-2" />
                                Download JSON
                            </a>
                            <a
                                href={`/api/analysis/${analysisId}/download/html`}
                                download
                                className={`btn-secondary ${report.status !== 'completed' ? 'opacity-50 pointer-events-none' : ''}`}
                            >
                                <Download className="w-4 h-4 inline mr-2" />
                                Download HTML
                            </a>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    );
}

function SummaryTab({ report }) {
    const summary = report.summary || {};
    const statistics = summary.statistics || {};

    return (
        <div className="space-y-6">
            {/* Highlights */}
            {summary.highlights && summary.highlights.length > 0 && (
                <div>
                    <h3 className="text-lg font-semibold mb-3">Key Highlights</h3>
                    <div className="space-y-2">
                        {summary.highlights.map((highlight, index) => (
                            <div
                                key={index}
                                className={`p-4 rounded-lg flex items-start gap-3 ${highlight.type === 'critical' ? 'bg-red-500/10 border border-red-500/30' :
                                    highlight.type === 'warning' ? 'bg-yellow-500/10 border border-yellow-500/30' :
                                        'bg-blue-500/10 border border-blue-500/30'
                                    }`}
                            >
                                <span className="text-2xl">{highlight.icon}</span>
                                <p className="flex-1">{highlight.text}</p>
                            </div>
                        ))}
                    </div>
                </div>
            )}

            {/* Statistics Grid */}
            <div>
                <h3 className="text-lg font-semibold mb-3">Statistics</h3>
                <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                    {Object.entries(statistics).map(([key, value]) => (
                        <div key={key} className="bg-dark-elevated rounded-lg p-4">
                            <div className="text-2xl font-bold text-blue-400">{value}</div>
                            <div className="text-sm text-gray-400 capitalize">{key.replace(/_/g, ' ')}</div>
                        </div>
                    ))}
                </div>
            </div>

            {/* Recommendation */}
            {report.risk && report.risk.recommendation ? (
                <div className="p-4 bg-purple-500/10 border border-purple-500/30 rounded-lg">
                    <h3 className="text-lg font-semibold mb-2">Recommendation</h3>
                    <p className="text-gray-300">{report.risk.recommendation}</p>
                </div>
            ) : (
                <div className="text-gray-400 italic">No recommendations available at this time.</div>
            )}
        </div>
    );
}

function PermissionsTab({ data }) {
    if (!data) {
        return <div className="text-gray-400 flex items-center justify-center p-8 border border-dark-border border-dashed rounded-lg">No permission data found. The analysis might still be pending.</div>;
    }
    if (data.error) {
        return <div className="text-red-400 bg-red-500/10 p-4 rounded-lg border border-red-500/20">Error loading permissions: {data.error}</div>;
    }

    return (
        <div className="space-y-6">
            <div className="grid grid-cols-3 gap-4">
                <div className="bg-red-500/10 border border-red-500/30 rounded-lg p-4 text-center">
                    <div className="text-3xl font-bold text-red-400">{data.dangerous_count || 0}</div>
                    <div className="text-sm text-gray-400">Dangerous</div>
                </div>
                <div className="bg-orange-500/10 border border-orange-500/30 rounded-lg p-4 text-center">
                    <div className="text-3xl font-bold text-orange-400">{data.special_count || 0}</div>
                    <div className="text-sm text-gray-400">Special</div>
                </div>
                <div className="bg-blue-500/10 border border-blue-500/30 rounded-lg p-4 text-center">
                    <div className="text-3xl font-bold text-blue-400">{data.total_count || 0}</div>
                    <div className="text-sm text-gray-400">Total</div>
                </div>
            </div>

            {data.permissions && data.permissions.length > 0 ? (
                <div className="space-y-2 max-h-96 overflow-y-auto custom-scrollbar">
                    {data.permissions.map((perm, index) => (
                        <div key={index} className="bg-dark-elevated rounded-lg p-3 flex items-center justify-between">
                            <div className="flex-1">
                                <div className="font-mono text-sm text-gray-300">{perm.name}</div>
                                <div className="text-xs text-gray-500">{perm.category}</div>
                            </div>
                            <span className={`badge ${perm.classification === 'Dangerous' ? 'badge-high' :
                                perm.classification === 'Special' ? 'badge-medium' :
                                    'bg-gray-500/20 text-gray-400'
                                }`}>
                                {perm.classification}
                            </span>
                        </div>
                    ))}
                </div>
            ) : (
                <div className="text-gray-500 italic text-center p-4 border border-dark-border border-dashed rounded-lg">No permissions detected.</div>
            )}
        </div>
    );
}

function SecretsTab({ data }) {
    if (!data) {
        return <div className="text-gray-400 flex items-center justify-center p-8 border border-dark-border border-dashed rounded-lg">
            <div className="text-center">
                <p className="mb-2">No secrets analysis available.</p>
                <p className="text-sm">This usually means the source code could not be decompiled.</p>
            </div>
        </div>;
    }
    if (data.error) {
        return <div className="text-red-400 bg-red-500/10 p-4 rounded-lg border border-red-500/20">Error loading secrets: {data.error}</div>;
    }

    const severityCounts = data.severity_counts || {};

    return (
        <div className="space-y-6">
            <div className="grid grid-cols-4 gap-4">
                <div className="bg-red-500/10 border border-red-500/30 rounded-lg p-4 text-center">
                    <div className="text-3xl font-bold text-red-400">{severityCounts.CRITICAL || 0}</div>
                    <div className="text-sm text-gray-400">Critical</div>
                </div>
                <div className="bg-orange-500/10 border border-orange-500/30 rounded-lg p-4 text-center">
                    <div className="text-3xl font-bold text-orange-400">{severityCounts.HIGH || 0}</div>
                    <div className="text-sm text-gray-400">High</div>
                </div>
                <div className="bg-yellow-500/10 border border-yellow-500/30 rounded-lg p-4 text-center">
                    <div className="text-3xl font-bold text-yellow-400">{severityCounts.MEDIUM || 0}</div>
                    <div className="text-sm text-gray-400">Medium</div>
                </div>
                <div className="bg-gray-500/10 border border-gray-500/30 rounded-lg p-4 text-center">
                    <div className="text-3xl font-bold text-gray-400">{data.total_secrets || 0}</div>
                    <div className="text-sm text-gray-400">Total</div>
                </div>
            </div>

            {data.secrets && data.secrets.length > 0 ? (
                <div className="space-y-2 max-h-96 overflow-y-auto custom-scrollbar">
                    {data.secrets.map((secret, index) => (
                        <div key={index} className="bg-dark-elevated rounded-lg p-3">
                            <div className="flex items-start justify-between mb-2">
                                <span className="font-semibold text-gray-200">{secret.type}</span>
                                <span className={`badge ${secret.severity === 'CRITICAL' ? 'badge-critical' :
                                    secret.severity === 'HIGH' ? 'badge-high' :
                                        'badge-medium'
                                    }`}>
                                    {secret.severity}
                                </span>
                            </div>
                            <div className="font-mono text-xs text-gray-400 break-all">{secret.value}</div>
                            <div className="text-xs text-gray-500 mt-1">{secret.file}</div>
                        </div>
                    ))}
                </div>
            ) : (
                <div className="text-gray-500 italic text-center p-4 border border-dark-border border-dashed rounded-lg">No hardcoded secrets detected.</div>
            )}
        </div>
    );
}

function NetworkingTab({ networking, urls, ips }) {
    if (!networking && !urls && !ips) {
        return <div className="text-gray-400 flex items-center justify-center p-8 border border-dark-border border-dashed rounded-lg">No networking analysis available.</div>;
    }

    const { issues = [], cleartext_traffic_allowed, has_network_security_config, has_certificate_pinning } = networking || {};
    const { domains = [], emails = [], phones = [], classified = {} } = urls || {};
    const { ip_info = [] } = ips || {};

    return (
        <div className="space-y-8">
            {/* Security Config Status */}
            {networking && (
                <div className="grid grid-cols-3 gap-4">
                    <div className={`rounded-lg p-4 text-center ${cleartext_traffic_allowed
                        ? 'bg-red-500/10 border border-red-500/30'
                        : 'bg-green-500/10 border border-green-500/30'
                        }`}>
                        <div className={`text-lg font-semibold ${cleartext_traffic_allowed ? 'text-red-400' : 'text-green-400'
                            }`}>
                            {cleartext_traffic_allowed ? 'ALLOWED' : 'BLOCKED'}
                        </div>
                        <div className="text-sm text-gray-400">Cleartext Traffic</div>
                    </div>

                    <div className={`rounded-lg p-4 text-center ${has_network_security_config
                        ? 'bg-green-500/10 border border-green-500/30'
                        : 'bg-orange-500/10 border border-orange-500/30'
                        }`}>
                        <div className={`text-lg font-semibold ${has_network_security_config ? 'text-green-400' : 'text-orange-400'
                            }`}>
                            {has_network_security_config ? 'PRESENT' : 'MISSING'}
                        </div>
                        <div className="text-sm text-gray-400">Security Config</div>
                    </div>

                    <div className={`rounded-lg p-4 text-center ${has_certificate_pinning
                        ? 'bg-green-500/10 border border-green-500/30'
                        : 'bg-orange-500/10 border border-orange-500/30'
                        }`}>
                        <div className={`text-lg font-semibold ${has_certificate_pinning ? 'text-green-400' : 'text-orange-400'
                            }`}>
                            {has_certificate_pinning ? 'ENABLED' : 'DISABLED'}
                        </div>
                        <div className="text-sm text-gray-400">Certificate Pinning</div>
                    </div>
                </div>
            )}

            {/* IP Addresses with Geo Location */}
            <div>
                <h3 className="text-lg font-semibold mb-3 flex items-center gap-2">
                    <Globe className="w-5 h-5 text-blue-400" />
                    Network Connections & Locations
                </h3>
                {ip_info.length > 0 ? (
                    <div className="bg-dark-elevated rounded-lg overflow-hidden border border-dark-border">
                        <table className="w-full text-left text-sm text-gray-400">
                            <thead className="bg-white/5 text-gray-200">
                                <tr>
                                    <th className="p-3">IP Address</th>
                                    <th className="p-3">Location</th>
                                    <th className="p-3">ISP/Org</th>
                                    <th className="p-3">Associated Domains</th>
                                </tr>
                            </thead>
                            <tbody className="divide-y divide-dark-border">
                                {ip_info.map((info, i) => (
                                    <tr key={i} className="hover:bg-white/5">
                                        <td className="p-3 font-mono text-blue-300">{info.ip}</td>
                                        <td className="p-3 flex items-center gap-2">
                                            {info.location.country !== 'Unknown' && (
                                                <img
                                                    src={`https://flagcdn.com/16x12/${info.location.country.toLowerCase()}.png`}
                                                    alt={info.location.country}
                                                    className="w-4 h-3 rounded-[2px]"
                                                    onError={(e) => e.target.style.display = 'none'}
                                                />
                                            )}
                                            {info.location.country}
                                        </td>
                                        <td className="p-3 truncate max-w-[150px]" title={info.location.isp}>{info.location.isp}</td>
                                        <td className="p-3 text-xs truncate max-w-[200px]" title={info.domains.join(', ')}>
                                            {info.domains.slice(0, 3).join(', ')}
                                            {info.domains.length > 3 && ` +${info.domains.length - 3}`}
                                        </td>
                                    </tr>
                                ))}
                            </tbody>
                        </table>
                    </div>
                ) : (
                    <div className="text-gray-500 italic p-4 border border-dark-border border-dashed rounded-lg">No IP addresses resolved.</div>
                )}
            </div>

            {/* Extracted Data Grid */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                {/* Domains */}
                <div>
                    <h3 className="text-lg font-semibold mb-3">Extracted Domains ({domains.length})</h3>

                    {/* Config Domains Highlight */}
                    {urls && urls.config_domains && urls.config_domains.length > 0 && (
                        <div className="mb-4">
                            <h4 className="text-xs font-bold text-blue-400 uppercase tracking-wider mb-2">High Priority (Manifest/Config)</h4>
                            <div className="bg-blue-500/10 border border-blue-500/20 rounded-lg p-2 max-h-40 overflow-y-auto custom-scrollbar">
                                <ul className="space-y-1 text-sm text-blue-200">
                                    {urls.config_domains.map((d, i) => (
                                        <li key={i} className="truncate select-all cursor-pointer hover:bg-white/5 p-1 rounded transition-colors" title="Declared in Manifest or Security Config">{d}</li>
                                    ))}
                                </ul>
                            </div>
                        </div>
                    )}

                    <div className="bg-dark-elevated rounded-lg p-4 max-h-60 overflow-y-auto custom-scrollbar">
                        {domains.length > 0 ? (
                            <ul className="space-y-1 text-sm text-gray-300">
                                {domains.map((d, i) => (
                                    <li key={i} className="truncate select-all cursor-text hover:text-white transition-colors">{d}</li>
                                ))}
                            </ul>
                        ) : <div className="text-gray-500 italic">No domains found.</div>}
                    </div>
                </div>

                {/* Emails */}
                <div>
                    <h3 className="text-lg font-semibold mb-3">Extracted Emails ({emails.length})</h3>
                    <div className="bg-dark-elevated rounded-lg p-4 max-h-60 overflow-y-auto custom-scrollbar">
                        {emails.length > 0 ? (
                            <ul className="space-y-1 text-sm text-gray-300">
                                {emails.map((e, i) => (
                                    <li key={i} className="truncate select-all cursor-text hover:text-white transition-colors">{e}</li>
                                ))}
                            </ul>
                        ) : <div className="text-gray-500 italic">No emails found.</div>}
                    </div>
                </div>
            </div>

            {/* Network Issues */}
            {issues.length > 0 && (
                <div>
                    <h3 className="text-lg font-semibold mb-3 text-red-400">Security Issues</h3>
                    <div className="space-y-2">
                        {issues.map((issue, index) => (
                            <div key={index} className="bg-dark-elevated rounded-lg p-4 border-l-4 border-red-500">
                                <div className="flex items-start justify-between mb-1">
                                    <span className="font-semibold text-gray-200">{issue.type}</span>
                                    <span className="text-xs font-bold text-red-400">{issue.severity}</span>
                                </div>
                                <p className="text-gray-400 text-sm">{issue.description}</p>
                            </div>
                        ))}
                    </div>
                </div>
            )}
        </div>
    );
}

function LibrariesTab({ data }) {
    if (!data) {
        return <div className="text-gray-400 flex items-center justify-center p-8 border border-dark-border border-dashed rounded-lg">No library analysis available.</div>;
    }
    if (data.error) {
        return <div className="text-red-400 bg-red-500/10 p-4 rounded-lg border border-red-500/20">Error loading library data: {data.error}</div>;
    }

    return (
        <div className="space-y-6">
            <div className="grid grid-cols-2 gap-4">
                <div className="bg-blue-500/10 border border-blue-500/30 rounded-lg p-4 text-center">
                    <div className="text-3xl font-bold text-blue-400">{data.library_count || 0}</div>
                    <div className="text-sm text-gray-400">Third-Party Libraries</div>
                </div>
                <div className="bg-purple-500/10 border border-purple-500/30 rounded-lg p-4 text-center">
                    <div className="text-3xl font-bold text-purple-400">{data.native_library_count || 0}</div>
                    <div className="text-sm text-gray-400">Native Libraries</div>
                </div>
            </div>

            {data.architectures && data.architectures.length > 0 && (
                <div>
                    <h3 className="text-lg font-semibold mb-3">Supported Architectures</h3>
                    <div className="flex flex-wrap gap-2">
                        {data.architectures.map((arch, index) => (
                            <span key={index} className="badge bg-green-500/20 text-green-400">
                                {arch}
                            </span>
                        ))}
                    </div>
                </div>
            )}

            {data.third_party_libraries && data.third_party_libraries.length > 0 ? (
                <div>
                    <h3 className="text-lg font-semibold mb-3">Detected Libraries</h3>
                    <div className="space-y-2 max-h-96 overflow-y-auto custom-scrollbar">
                        {data.third_party_libraries.map((lib, index) => (
                            <div key={index} className="bg-dark-elevated rounded-lg p-3 flex items-center justify-between">
                                <div>
                                    <div className="font-semibold text-gray-200">{lib.name}</div>
                                    <div className="text-xs text-gray-500">{lib.package}</div>
                                </div>
                                <span className="badge bg-blue-500/20 text-blue-400">{lib.category}</span>
                            </div>
                        ))}
                    </div>
                </div>
            ) : (
                <div className="text-gray-500 italic text-center p-4 border border-dark-border border-dashed rounded-lg">No third-party libraries detected.</div>
            )}
        </div>
    );
}

function ResourcesTab({ data, analysisId }) {
    if (!data) {
        return <div className="text-gray-400 flex items-center justify-center p-8 border border-dark-border border-dashed rounded-lg">No resource data available.</div>;
    }

    const { images = {}, layouts = {}, raw_files = {} } = data;

    return (
        <div className="space-y-6">
            {/* Stats */}
            <div className="grid grid-cols-4 gap-4">
                <div className="bg-dark-elevated rounded-lg p-4 text-center">
                    <div className="text-3xl font-bold text-blue-400">{images.count || 0}</div>
                    <div className="text-sm text-gray-400">Images</div>
                </div>
                <div className="bg-dark-elevated rounded-lg p-4 text-center">
                    <div className="text-3xl font-bold text-green-400">{layouts.count || 0}</div>
                    <div className="text-sm text-gray-400">Layouts</div>
                </div>
                <div className="bg-dark-elevated rounded-lg p-4 text-center">
                    <div className="text-3xl font-bold text-orange-400">{raw_files.count || 0}</div>
                    <div className="text-sm text-gray-400">Raw Files</div>
                </div>
                <div className="bg-dark-elevated rounded-lg p-4 text-center">
                    <div className="text-3xl font-bold text-purple-400">{data.strings_count || 0}</div>
                    <div className="text-sm text-gray-400">Strings</div>
                </div>
            </div>

            {/* Images Grid */}
            <div>
                <h3 className="text-lg font-semibold mb-3">Extracted Images (Top 50)</h3>
                {images.files && images.files.length > 0 ? (
                    <div className="grid grid-cols-4 md:grid-cols-6 lg:grid-cols-8 gap-4 bg-dark-elevated p-4 rounded-lg max-h-[500px] overflow-y-auto custom-scrollbar">
                        {images.files.map((img, i) => (
                            <div key={i} className="group relative aspect-square bg-gray-800/50 rounded-lg flex items-center justify-center overflow-hidden border border-white/5 hover:border-blue-500/50 transition-colors">
                                <img
                                    src={`http://localhost:8000/files/analysis_${analysisId}/decoded/${img.path}`}
                                    alt={img.name}
                                    className="max-w-full max-h-full object-contain p-2"
                                    loading="lazy"
                                />
                                <div className="absolute inset-x-0 bottom-0 bg-black/80 text-[10px] text-center py-1 opacity-0 group-hover:opacity-100 transition-opacity truncate px-1">
                                    {img.name}
                                </div>
                            </div>
                        ))}
                    </div>
                ) : (
                    <div className="text-gray-500 italic p-4 border border-dark-border border-dashed rounded-lg">No visible images found.</div>
                )}
            </div>

            {/* Other Files Lists */}
            <div className="grid grid-cols-2 gap-6">
                <div>
                    <h3 className="text-lg font-semibold mb-3">Layout Files</h3>
                    <div className="bg-dark-elevated rounded-lg p-4 max-h-60 overflow-y-auto custom-scrollbar">
                        {layouts.files && layouts.files.length > 0 ? (
                            <ul className="space-y-1 text-sm text-gray-300">
                                {layouts.files.map((f, i) => (
                                    <li key={i} className="truncate">{f}</li>
                                ))}
                            </ul>
                        ) : <div className="text-gray-500 italic">No layout files found.</div>}
                    </div>
                </div>
                <div>
                    <h3 className="text-lg font-semibold mb-3">Raw Resources</h3>
                    <div className="bg-dark-elevated rounded-lg p-4 max-h-60 overflow-y-auto custom-scrollbar">
                        {raw_files.files && raw_files.files.length > 0 ? (
                            <ul className="space-y-1 text-sm text-gray-300">
                                {raw_files.files.map((f, i) => (
                                    <li key={i} className="truncate flex justify-between">
                                        <span>{f.name}</span>
                                        <span className="text-gray-500 text-xs">{Math.round(f.size / 1024)} KB</span>
                                    </li>
                                ))}
                            </ul>
                        ) : <div className="text-gray-500 italic">No raw files found.</div>}
                    </div>
                </div>
            </div>
        </div>
    );
}

// Tree Item component for File Explorer
const TreeItem = ({ item, level = 0, onSelect }) => {
    const [expanded, setExpanded] = useState(false);

    // Auto-expand first level for visibility
    useEffect(() => {
        if (level === 0) setExpanded(true);
    }, [level]);

    const handleClick = () => {
        if (item.type === 'directory') {
            setExpanded(!expanded);
        } else {
            onSelect(item);
        }
    };

    return (
        <div>
            <div
                className={`flex items-center gap-2 py-1 px-2 hover:bg-white/5 cursor-pointer rounded select-none ${level > 0 ? 'ml-4' : ''}`}
                onClick={handleClick}
            >
                {item.type === 'directory' ? (
                    <>
                        {expanded ? <ChevronDown className="w-4 h-4 text-gray-400" /> : <ChevronRight className="w-4 h-4 text-gray-400" />}
                        <Folder className="w-4 h-4 text-blue-400" />
                    </>
                ) : (
                    <File className="w-4 h-4 text-gray-500 ml-6" />
                )}
                <span className={`text-sm truncate ${item.type === 'directory' ? 'text-gray-200' : 'text-gray-400'}`}>
                    {item.name}
                </span>
            </div>
            {expanded && item.children && (
                <div>
                    {item.children.map((child, idx) => (
                        <TreeItem key={idx} item={child} level={level + 1} onSelect={onSelect} />
                    ))}
                </div>
            )}
        </div>
    );
};

function SourceCodeTab({ analysisId }) {
    const [viewMode, setViewMode] = useState('tree'); // 'tree' or 'search'
    const [fileTree, setFileTree] = useState(null);
    const [selectedFile, setSelectedFile] = useState(null);
    const [fileContent, setFileContent] = useState(null);
    const [loadingTree, setLoadingTree] = useState(false);
    const [loadingFile, setLoadingFile] = useState(false);
    const [error, setError] = useState(null);

    // Search state
    const [query, setQuery] = useState('');
    const [searchResults, setSearchResults] = useState(null);
    const [searching, setSearching] = useState(false);

    useEffect(() => {
        if (viewMode === 'tree' && !fileTree) {
            loadFileTree();
        }
    }, [viewMode]);

    const loadFileTree = async () => {
        setLoadingTree(true);
        try {
            const data = await getSourceTree(analysisId, 4); // Depth 4
            setFileTree(data.tree);
        } catch (err) {
            console.error(err);
            setError('Failed to load source tree. It might not be ready yet.');
        } finally {
            setLoadingTree(false);
        }
    };

    const handleFileSelect = async (file) => {
        setSelectedFile(file);
        setLoadingFile(true);
        setFileContent(null);
        try {
            const data = await getSourceFile(analysisId, file.path);
            setFileContent(data);
        } catch (err) {
            console.error(err);
            setFileContent({ error: 'Failed to load file content' });
        } finally {
            setLoadingFile(false);
        }
    };

    const handleSearch = async (e) => {
        e.preventDefault();
        if (!query.trim()) return;

        setSearching(true);
        setSearchResults(null);
        try {
            const data = await searchSource(analysisId, query);
            setSearchResults(data);
        } catch (err) {
            console.error(err);
        } finally {
            setSearching(false);
        }
    };

    return (
        <div className="h-[650px] flex flex-col">
            {/* Toolbar */}
            <div className="flex gap-4 mb-4 pb-4 border-b border-dark-border">
                <button
                    onClick={() => setViewMode('tree')}
                    className={`btn-sm flex items-center ${viewMode === 'tree' ? 'btn-primary' : 'btn-secondary'}`}
                >
                    <Folder className="w-4 h-4 mr-2" />
                    File Explorer
                </button>
                <button
                    onClick={() => setViewMode('search')}
                    className={`btn-sm flex items-center ${viewMode === 'search' ? 'btn-primary' : 'btn-secondary'}`}
                >
                    <Search className="w-4 h-4 mr-2" />
                    Search
                </button>
            </div>

            {viewMode === 'tree' ? (
                <div className="flex-1 flex gap-4 overflow-hidden h-full">
                    {/* File Tree Sidebar */}
                    <div className="w-1/3 bg-dark-bg border border-dark-border rounded-lg overflow-y-auto p-2 custom-scrollbar">
                        {loadingTree ? (
                            <div className="flex justify-center p-4"><div className="animate-spin w-6 h-6 border-2 border-blue-500 rounded-full border-t-transparent"></div></div>
                        ) : error ? (
                            <div className="text-red-400 p-2 text-sm text-center">{error}</div>
                        ) : fileTree && fileTree.length > 0 ? (
                            <div className="space-y-1">
                                {fileTree.map((item, idx) => (
                                    <TreeItem key={idx} item={item} onSelect={handleFileSelect} />
                                ))}
                            </div>
                        ) : (
                            <div className="text-gray-500 p-4 text-center text-sm">No files found. The source code might not be fully decompiled yet.</div>
                        )}
                    </div>

                    {/* File Viewer */}
                    <div className="flex-1 bg-dark-bg border border-dark-border rounded-lg overflow-hidden flex flex-col">
                        {selectedFile ? (
                            <>
                                <div className="bg-dark-elevated px-4 py-2 border-b border-dark-border flex justify-between items-center">
                                    <span className="text-sm font-mono text-gray-300">{selectedFile.path}</span>
                                    <span className="text-xs text-gray-500">{selectedFile.size} bytes</span>
                                </div>
                                <div className="flex-1 overflow-auto p-4 custom-scrollbar">
                                    {loadingFile ? (
                                        <div className="flex justify-center items-center h-full">
                                            <div className="animate-spin w-8 h-8 border-2 border-blue-500 rounded-full border-t-transparent"></div>
                                        </div>
                                    ) : fileContent?.error ? (
                                        <div className="text-red-400 text-center mt-10">{fileContent.error}</div>
                                    ) : (
                                        <div className="relative">
                                            <div className="absolute left-0 top-0 bottom-0 w-8 bg-dark-elevated/50 border-r border-dark-border flex flex-col items-center pt-4 text-xs text-gray-600 select-none">
                                                {/* Line numbers could go here */}
                                            </div>
                                            <pre className="font-mono text-sm text-gray-300 whitespace-pre-wrap pl-2">
                                                {fileContent?.content}
                                            </pre>
                                        </div>
                                    )}
                                </div>
                            </>
                        ) : (
                            <div className="flex-1 flex flex-col items-center justify-center text-gray-500">
                                <FileCode className="w-16 h-16 mb-4 opacity-20" />
                                <p>Select a file to view content</p>
                            </div>
                        )}
                    </div>
                </div>
            ) : (
                /* Search Mode */
                <div className="flex-1 flex flex-col overflow-hidden">
                    <form onSubmit={handleSearch} className="flex gap-4 mb-4">
                        <input
                            type="text"
                            value={query}
                            onChange={(e) => setQuery(e.target.value)}
                            placeholder="Search in source code..."
                            className="flex-1 bg-dark-bg border border-dark-border rounded-lg px-4 py-2 text-gray-200 focus:outline-none focus:border-blue-500"
                        />
                        <button type="submit" disabled={searching} className="btn-primary">
                            {searching ? 'Searching...' : 'Search'}
                        </button>
                    </form>

                    <div className="flex-1 overflow-y-auto space-y-4 pr-2 custom-scrollbar">
                        {searchResults?.matches?.map((match, index) => (
                            <div key={index} className="bg-dark-elevated rounded-lg border border-dark-border overflow-hidden">
                                <div className="bg-dark-bg px-4 py-2 border-b border-dark-border flex justify-between">
                                    <span className="font-mono text-blue-400 text-sm">{match.file}</span>
                                    <span className="text-gray-500 text-xs">Line {match.line}</span>
                                </div>
                                <pre className="p-4 font-mono text-sm text-gray-300 whitespace-pre-wrap overflow-x-auto">
                                    {match.content}
                                </pre>
                            </div>
                        ))}
                        {searchResults && searchResults.matches.length === 0 && (
                            <div className="text-center text-gray-500 py-10">No matches found</div>
                        )}
                    </div>
                </div>
            )}
        </div>
    );
}
