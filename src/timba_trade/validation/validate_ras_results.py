from __future__ import annotations
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

from timba_trade.validation.vali_helper import TradeValidationHelper
from timba_trade.core.OutputManager import OutputManager
import timba_trade.paramters.validation_params as vp
import logging
logger = logging.getLogger(__name__)

def run_trade_validation(
    file_path: Path = None,
    df: pd.DataFrame = None,
    original_export_var: str = "Export_bilateral_original",
    ras_export_var: str = "Export_bilateral",
    ras_total_var: str = "X_q_o",
    x_var: str = "export_share_original",
    y_var: str = "export_share_ras",
    method: str = "mad",
    threshold: float | None = None,
    min_abs_dev: float = 0.0,
    show_plots: bool = False,
) -> dict:
    tv = TradeValidationHelper()
    export_index = list(vp.DEFAULT_EXPORT_INDEX)
    error_group_index = list(vp.DEFAULT_ERROR_GROUP_INDEX)

    # load data
    if df is None:
        data = pd.read_parquet(file_path)
        logger.info(f"Loaded observations: {len(data):,}")
    else:
        data = df
        logger.info(f"Dataframe has observations: {len(data):,}")

    data = tv.calculate_export_shares(
        df=data,
        export_index=export_index,
        original_export_var=original_export_var,
        ras_export_var=ras_export_var,
        ras_total_var=ras_total_var,
    )

    # for variable in ("export_share_ras", "export_share_original"):
    #     logger.info(data[variable].sort_values(ascending=False))
    #     logger.info(data[variable].describe())

    df = data[vp.VALIDATION_COLUMNS].copy()
    logger.info("Start validation of RAS results")

    # regression with all data (including potential outliers)
    original_regression = tv.estimate_ols(
        df=df, x_var=x_var, y_var=y_var
    )

    # plot all data
    original_fig, _ = tv.plot_regression(
        regression=original_regression,
        title="RAS-adjusted vs. original export shares",
        x_label=x_var,
        y_label=y_var,
    )

    # calculate outlier risk, by chosen method
    df = tv.calculate_error_risk_score(
        df=df,
        group_index=error_group_index,
        method=method,
        threshold=threshold,
        min_abs_dev=min_abs_dev,
        ras_share_var=y_var,
        original_share_var=x_var,
    )

    if show_plots:
        # prepare plot without outliers
        regular_data, outlier_data = tv.filter_by_error_risk(df=df)

        filtered_regression = tv.estimate_ols(
            df=regular_data, x_var=x_var, y_var=y_var
        )
        logger.info(f"Method: {method}")
        logger.info(f"Threshold: {threshold}")
        logger.info(f"Min. absolute deviation: {min_abs_dev}")
        logger.info(f"Original observations: {len(regular_data) + len(outlier_data):,}")
        logger.info(f"Excluded observations: {len(outlier_data):,}")
        logger.info(f"Remaining observations: {len(regular_data):,}")
        logger.info(f"R²: {filtered_regression['r2']:.6f}")

        filtered_fig, _ = tv.plot_regression(
            regression=filtered_regression,
            title=(
                "RAS-adjusted vs. original export shares\n"
                f"Outlier exclusion ({method}, threshold = {threshold}, "
                f"min. dev. = {min_abs_dev})"
            ),
            x_label=x_var,
            y_label=y_var,
            regular_data=regular_data,
        )
        plt.show()

    return df
