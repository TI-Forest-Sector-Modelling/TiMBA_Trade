DEFAULT_EXPORT_INDEX = ("Reporter", "Commodity", "Period")
DEFAULT_ERROR_GROUP_INDEX = ("Reporter", "Commodity")

VALIDATION_COLUMNS = [
    "Reporter",
    "Partner",
    "Commodity",
    "Period",
    "export_share_ras",
    "export_share_original",
]

METHODS = ("mad", "zscore", "iqr", "fixed")
DEFAULT_THRESHOLDS = {
    "mad": 10.0,
    "zscore": 3.0,
    "iqr": 1.5,
    "fixed": 0.05,
}
