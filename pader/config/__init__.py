"""Configuration loading. Report structure, prompts and product metadata are data, not code."""

from pader.config.settings import (
    CONFIG_DIR,
    DATA_DIR,
    DEFAULT_MODEL,
    DEFAULT_PRODUCT,
    DEFAULT_PROVIDER,
    DEFAULT_REPORT_TYPE,
    NOT_SUPPLIED,
    OUTPUT_DIR,
    PRODUCTS_DIR,
    PROJECT_ROOT,
    REPORTS_DIR,
    ConfigError,
    ReportConfig,
    SectionConfig,
    available_products,
    available_report_types,
    load_product_config,
    load_report_config,
    resolve_dataset,
)

__all__ = [
    "CONFIG_DIR", "DATA_DIR", "OUTPUT_DIR", "PRODUCTS_DIR", "PROJECT_ROOT", "REPORTS_DIR",
    "DEFAULT_MODEL", "DEFAULT_PRODUCT", "DEFAULT_PROVIDER", "DEFAULT_REPORT_TYPE", "NOT_SUPPLIED",
    "ConfigError", "ReportConfig", "SectionConfig",
    "available_products", "available_report_types",
    "load_product_config", "load_report_config", "resolve_dataset",
]
