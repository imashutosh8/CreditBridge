import json
import os

cells = [
    {
        "cell_type": "markdown",
        "metadata": {},
        "source": [
            "# CreditBridge — Exploratory Data Analysis (EDA)\n",
            "\n",
            "> **Dataset**: [`data/synthetic_applicants.csv`](file:///d:/Projects/CreditScore/data/synthetic_applicants.csv)  \n",
            "> **Records**: 10,000 synthetic underserved credit applicants  \n",
            "> **Target**: `target_repayment` (1 = Repaid, 0 = Defaulted)\n",
            "\n",
            "---\n",
            "\n",
            "## Executive Summary & Objectives\n",
            "\n",
            "This notebook performs a comprehensive exploratory data analysis on alternative financial features to understand distributions, missingness patterns, demographic equity baselines, and feature correlations with credit default outcomes.\n",
            "\n",
            "### Key Analysis Sections:\n",
            "1. **Target Repayment Rate & Baseline Class Distribution**\n",
            "2. **Demographic Breakdown** (`gender`, `region`, `income_bracket`)\n",
            "3. **Income & Transaction Distributions** (log-normal, volume, transaction frequency)\n",
            "4. **Utility Payment Punctuality vs Default Risk**\n",
            "5. **Micro-Business Tenure & Reinvestment Activity**\n",
            "6. **Volatility & Income Growth Trajectories**\n",
            "7. **Missing Value Audit & Outlier Analysis**\n",
            "8. **Feature Correlation Matrix & Target Heatmap**\n"
        ]
    },
    {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "import numpy as np\n",
            "import pandas as pd\n",
            "import matplotlib.pyplot as plt\n",
            "import seaborn as sns\n",
            "\n",
            "# Set visualization style\n",
            "plt.style.use('seaborn-v0_8-whitegrid' if 'seaborn-v0_8-whitegrid' in plt.style.available else 'default')\n",
            "plt.rcParams['figure.figsize'] = (10, 6)\n",
            "plt.rcParams['font.size'] = 10\n",
            "\n",
            "# Load dataset\n",
            "df = pd.read_csv('../data/synthetic_applicants.csv')\n",
            "print(f\"Dataset Loaded Successfully! Shape: {df.shape}\")\n",
            "df.head()\n"
        ]
    },
    {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "# Data Types & Missing Value Audit\n",
            "missing_summary = pd.DataFrame({\n",
            "    'Missing_Count': df.isnull().sum(),\n",
            "    'Missing_Percentage': (df.isnull().sum() / len(df)) * 100\n",
            "})\n",
            "print(\"=== MISSING VALUE SUMMARY ===\")\n",
            "print(missing_summary[missing_summary['Missing_Count'] > 0])\n"
        ]
    },
    {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "# Target Repayment Distribution & Demographics\n",
            "fig, axes = plt.subplots(1, 3, figsize=(18, 5))\n",
            "\n",
            "# 1. Target Repayment Pie Chart\n",
            "target_counts = df['target_repayment'].value_counts()\n",
            "axes[0].pie(target_counts, labels=['Repaid (1)', 'Defaulted (0)'], autopct='%1.1f%%', colors=['#10b981', '#ef4444'], startangle=90)\n",
            "axes[0].set_title(\"Target Repayment Outcome Distribution\")\n",
            "\n",
            "# 2. Gender Distribution\n",
            "sns.countplot(data=df, x='gender', hue='target_repayment', palette=['#ef4444', '#10b981'], ax=axes[1])\n",
            "axes[1].set_title(\"Repayment Status by Gender\")\n",
            "\n",
            "# 3. Region Distribution\n",
            "sns.countplot(data=df, x='region', hue='target_repayment', palette=['#ef4444', '#10b981'], ax=axes[2])\n",
            "axes[2].set_title(\"Repayment Status by Region\")\n",
            "\n",
            "plt.tight_layout()\n",
            "plt.show()\n"
        ]
    },
    {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "# Income & Transaction Volume Distributions (Log-Normal Analysis)\n",
            "fig, axes = plt.subplots(2, 2, figsize=(16, 10))\n",
            "\n",
            "# Monthly Income Distribution\n",
            "sns.histplot(df['monthly_income'], kde=True, ax=axes[0, 0], color='#0284c7', bins=40)\n",
            "axes[0, 0].set_title(\"Monthly Income Distribution ($USD)\")\n",
            "\n",
            "# Log Monthly Income Distribution\n",
            "sns.histplot(np.log1p(df['monthly_income']), kde=True, ax=axes[0, 1], color='#0369a1', bins=40)\n",
            "axes[0, 1].set_title(\"Log(Monthly Income) Distribution\")\n",
            "\n",
            "# Monthly Transaction Volume Distribution\n",
            "sns.histplot(df['monthly_transaction_volume'], kde=True, ax=axes[1, 0], color='#8b5cf6', bins=40)\n",
            "axes[1, 0].set_title(\"Monthly Transaction Volume ($USD)\")\n",
            "\n",
            "# Transaction Count vs Repayment Status\n",
            "sns.boxplot(data=df, x='target_repayment', y='monthly_transaction_count', palette=['#ef4444', '#10b981'], ax=axes[1, 1])\n",
            "axes[1, 1].set_title(\"Transaction Count by Repayment Status\")\n",
            "axes[1, 1].set_xticklabels(['Defaulted (0)', 'Repaid (1)'])\n",
            "\n",
            "plt.tight_layout()\n",
            "plt.show()\n"
        ]
    },
    {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "# Payment Punctuality & Business Metrics\n",
            "df['punctuality_ratio'] = df['utility_on_time_count'] / df['utility_bill_count']\n",
            "\n",
            "fig, axes = plt.subplots(1, 2, figsize=(16, 5))\n",
            "\n",
            "# Punctuality Ratio Boxplot\n",
            "sns.boxplot(data=df.dropna(subset=['punctuality_ratio']), x='target_repayment', y='punctuality_ratio', palette=['#ef4444', '#10b981'], ax=axes[0])\n",
            "axes[0].set_title(\"Utility Payment Punctuality Ratio vs Repayment Status\")\n",
            "axes[0].set_xticklabels(['Defaulted (0)', 'Repaid (1)'])\n",
            "\n",
            "# Business Months vs Repayment\n",
            "sns.violinplot(data=df[df['business_months'] > 0], x='target_repayment', y='business_months', palette=['#ef4444', '#10b981'], ax=axes[1])\n",
            "axes[1].set_title(\"Micro-Business Tenure (Months) vs Repayment Status\")\n",
            "axes[1].set_xticklabels(['Defaulted (0)', 'Repaid (1)'])\n",
            "\n",
            "plt.tight_layout()\n",
            "plt.show()\n"
        ]
    },
    {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "# Feature Correlation Matrix\n",
            "num_cols = df.select_dtypes(include=[np.number]).columns\n",
            "corr_matrix = df[num_cols].corr()\n",
            "\n",
            "plt.figure(figsize=(12, 10))\n",
            "sns.heatmap(corr_matrix, annot=True, fmt='.2f', cmap='coolwarm', vmin=-1, vmax=1, linewidths=0.5)\n",
            "plt.title(\"Numerical Feature Correlation Matrix & Target Relationships\")\n",
            "plt.tight_layout()\n",
            "plt.show()\n"
        ]
    }
]

notebook_json = {
    "cells": cells,
    "metadata": {
        "language_info": {
            "name": "python"
        }
    },
    "nbformat": 4,
    "nbformat_minor": 2
}

os.makedirs('notebooks', exist_ok=True)
with open('notebooks/01_exploratory_analysis.ipynb', 'w', encoding='utf-8') as f:
    json.dump(notebook_json, f, indent=2)

print("Created notebooks/01_exploratory_analysis.ipynb successfully!")
