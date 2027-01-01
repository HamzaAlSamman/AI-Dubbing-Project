"""End-to-end evaluation framework for the Arabic educational dubbing project.

Model-free, deterministic helpers: statistics (bootstrap / paired tests / agreement),
text metrics for Arabic, synchronisation metrics, audio level metrics, the joint
end-to-end gate, error-propagation analysis, cost, and the evaluation matrix renderer.
Heavy model-based metrics (MetricX, COMET, PESQ, Whisper, SyncNet...) are called through
thin optional wrappers so the core stays testable offline.
"""
__version__ = "1.0.0"
