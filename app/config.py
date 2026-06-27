import os

class Config:
    """Application configuration"""
    
    # Flask config
    DEBUG = os.getenv('DEBUG', 'False').lower() == 'true'
    HOST = os.getenv('HOST', '0.0.0.0')
    PORT = int(os.getenv('PORT', 5000))
    
    # Metrics config
    METRICS_PORT = int(os.getenv('METRICS_PORT', 8000))
    METRICS_ENABLED = os.getenv('METRICS_ENABLED', 'True').lower() == 'true'
    
    # Monitoring thresholds
    CPU_WARNING_THRESHOLD = float(os.getenv('CPU_WARNING_THRESHOLD', 80.0))
    CPU_CRITICAL_THRESHOLD = float(os.getenv('CPU_CRITICAL_THRESHOLD', 90.0))
    MEMORY_WARNING_THRESHOLD = float(os.getenv('MEMORY_WARNING_THRESHOLD', 85.0))
    MEMORY_CRITICAL_THRESHOLD = float(os.getenv('MEMORY_CRITICAL_THRESHOLD', 95.0))
    
    # Application settings
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    SIMULATE_LOAD = os.getenv('SIMULATE_LOAD', 'False').lower() == 'true'
