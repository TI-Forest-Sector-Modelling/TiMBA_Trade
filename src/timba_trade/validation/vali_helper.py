from __future__ import annotations

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import timba_trade.paramters.validation_params as vp
import logging
logger = logging.getLogger(__name__)


class TradeValidationHelper:

    @staticmethod
    def trade_groupby(
        df: pd.DataFrame,
        new_var_name: str,
        index: list[str],
        variable: str,
    ) -> pd.DataFrame:

        df[new_var_name] = df.groupby(index, dropna=False)[variable].transform("sum")
        return df

    @staticmethod
    def calculate_export_shares(
        df: pd.DataFrame,
        export_index: list[str],
        original_export_var: str = "Export_bilateral_original",
        ras_export_var: str = "Export_bilateral",
        ras_total_var: str = "X_q_o",
    ) -> pd.DataFrame:

        TradeValidationHelper.trade_groupby(
            df=df,
            new_var_name="ori_total_exports",
            index=export_index,
            variable=original_export_var,
        )

        df["export_share_ras"] = df[ras_export_var] / df[ras_total_var]
        df["export_share_original"] = df[original_export_var] / df["ori_total_exports"]
        logger.info("calculate_export_shares")

        return df

    @staticmethod
    def _score_mad(df: pd.DataFrame, group_index: list[str]) -> pd.Series:
        keys = [df[c] for c in group_index]

        df["Dev_median"] = df["Dev"].groupby(keys).transform("median")

        abs_dev = (df["Dev"] - df["Dev_median"]).abs()
        df["Dev_MAD"] = abs_dev.groupby(keys).transform("median")

        valid_mad = df["Dev_MAD"].where(df["Dev_MAD"] > 0)
        return 0.6745 * (df["Dev"] - df["Dev_median"]) / valid_mad

    @staticmethod
    def _score_zscore(df: pd.DataFrame, group_index: list[str]) -> pd.Series:
        grouped = df.groupby(group_index)["Dev"]

        df["Dev_mean"] = grouped.transform("mean")
        df["Dev_std"] = grouped.transform("std")

        valid_std = df["Dev_std"].where(df["Dev_std"] > 0)
        return (df["Dev"] - df["Dev_mean"]) / valid_std

    @staticmethod
    def _score_iqr(df: pd.DataFrame, group_index: list[str]) -> pd.Series:
        grouped = df.groupby(group_index)["Dev"]

        df["Dev_Q1"] = grouped.transform(lambda x: x.quantile(0.25))
        df["Dev_Q3"] = grouped.transform(lambda x: x.quantile(0.75))
        df["Dev_IQR"] = df["Dev_Q3"] - df["Dev_Q1"]

        valid_iqr = df["Dev_IQR"].where(df["Dev_IQR"] > 0)
        return (df["Dev"] - df["Dev_Q3"]) / valid_iqr

    @staticmethod
    def _score_fixed(df: pd.DataFrame, group_index: list[str]) -> pd.Series:
        return df["Dev"]

    @staticmethod
    def calculate_error_risk_score(
        df: pd.DataFrame,
        group_index: list[str],
        method: str = "mad",
        threshold: float | None = None,
        min_abs_dev: float = 0.0,
        ras_share_var: str = "export_share_ras",
        original_share_var: str = "export_share_original",
    ) -> pd.DataFrame:
        scorers = {
            "mad": TradeValidationHelper._score_mad,
            "zscore": TradeValidationHelper._score_zscore,
            "iqr": TradeValidationHelper._score_iqr,
            "fixed": TradeValidationHelper._score_fixed,
        }

        if method not in scorers:
            raise ValueError(f"Unknown method '{method}'. Choose from {vp.METHODS}.")

        if threshold is None:
            threshold = vp.DEFAULT_THRESHOLDS[method]

        # Absolute deviation
        df["residual"] = df[ras_share_var] - df[original_share_var]
        df["Dev"] = df["residual"].abs()

        # Method-specific score
        df["error_risk_score"] = scorers[method](df, group_index)

        # Outlier flag (NaN-Scores ergeben automatisch False)
        df["is_outlier"] = (
            (df["error_risk_score"] >= threshold) & (df["Dev"] >= min_abs_dev)
        )

        return df

    @staticmethod
    def calculate_r2(y: np.ndarray, y_pred: np.ndarray) -> float:

        ss_res = np.sum((y - y_pred) ** 2)
        ss_tot = np.sum((y - y.mean()) ** 2)

        if ss_tot == 0:
            return 1.0 if ss_res == 0 else 0.0

        return 1 - ss_res / ss_tot

    @staticmethod
    def estimate_ols(
        df: pd.DataFrame,
        x_var: str,
        y_var: str,
    ) -> dict:

        plot_data = (
            df[[x_var, y_var]]
            .replace([np.inf, -np.inf], np.nan)
            .dropna()
        )

        X = plot_data[x_var].to_numpy()
        y = plot_data[y_var].to_numpy()

        denominator = np.dot(X, X)

        # OLS without intercept
        beta = np.dot(X, y) / denominator
        y_pred = beta * X

        return {
            "N": len(X),
            "beta": beta,
            "r2": TradeValidationHelper.calculate_r2(y=y, y_pred=y_pred),
            "X": X,
            "y": y,
            "y_pred": y_pred,
            "plot_data": plot_data,
        }

    @staticmethod
    def filter_by_error_risk(
        df: pd.DataFrame,
        score_var: str = "error_risk_score",
        outlier_var: str = "is_outlier",
    ) -> tuple[pd.DataFrame, pd.DataFrame]:
        """Trennt anhand der Spalte 'is_outlier' (siehe calculate_error_risk_score)."""

        share_cols = ["export_share_original", "export_share_ras"]

        plot_data = (
            df[share_cols + [score_var, outlier_var]]
            .replace([np.inf, -np.inf], np.nan)
            .dropna(subset=share_cols)
        )

        is_outlier = plot_data[outlier_var].astype(bool)

        regular_data = plot_data[~is_outlier].copy()
        outlier_data = plot_data[is_outlier].copy()

        return regular_data, outlier_data

    @staticmethod
    def plot_regression(
        regression: dict,
        title: str,
        x_label: str = "Original export share",
        y_label: str = "RAS-adjusted export share",
        regular_data: pd.DataFrame | None = None,
        show_legend: bool = True,
        figsize: tuple = (8, 8),
    ) -> tuple:
        fig, ax = plt.subplots(figsize=figsize)
        if regular_data is not None:
            ax.scatter(
                regular_data["export_share_original"],
                regular_data["export_share_ras"],
                alpha=0.3,
                s=15,
                color="steelblue",
                label="Observations (below threshold)",
            )
        else:
            ax.scatter(
                regression["X"],
                regression["y"],
                alpha=0.3,
                s=15,
                label="Observations",
            )

        # Perfect fit
        ax.plot([0, 1], [0, 1], "r--", linewidth=1.5, label="Perfect fit")

        # Regression line
        ax.plot(
            [0, 1],
            [0, regression["beta"]],
            color="green",
            linewidth=2,
            label=f"OLS (β = {regression['beta']:.3f})",
        )

        # R² annotation
        ax.text(
            0.05,
            0.95,
            f"$R^2$ = {regression['r2']:.4f}",
            transform=ax.transAxes,
            verticalalignment="top",
            bbox=dict(facecolor="white", alpha=0.8),
        )

        ax.set(
            xlabel=x_label,
            ylabel=y_label,
            title=title,
            xlim=(0, 1),
            ylim=(0, 1),
        )

        ax.grid(alpha=0.2)

        if show_legend:
            ax.legend(loc="upper left")

        fig.tight_layout()

        return fig, ax
    