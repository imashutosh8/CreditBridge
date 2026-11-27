import nbformat as nbf

nb = nbf.v4.new_notebook()

# Markdown cell 1: Title & Executive Summary
m1 = """# CreditBridge — Exploratory Data Analysis (EDA)

> **Dataset**: [`data/synthetic_applicants.csv`](file:///d:/Projects/CreditScore/data/synthetic_applicants.csv)  
> **Records**: 10,000 synthetic underserved credit applicants  
> **Target**: `target_repayment` (1 = Repaid, 0 = Defaulted)

---

## Executive Summary & Objectives

This notebook performs a comprehensive exploratory data analysis on alternative financial features to understand distributions, missingness patterns, demographic equity baselines, and feature correlations with credit default outcomes.

### Key Analysis Sections:
1. **Target Repayment Rate & Baseline Class Distribution**
2. **Demographic Breakdown** (`gender`, `region`, `income_bracket`)
3. **Income & Transaction Distributions** (log-normal, volume, transaction frequency)
4. **Utility Payment Punctuality vs Default Risk**
5. **Micro-Business Tenure & Reinvestment Activity**
6. **Volatility & Income Growth Trajectories**
7. **Missing Value Audit & Outlier Analysis**
8. **Feature Correlation Matrix & Target Heatmap**
"""

# Code cell 1: Imports and Setup
c1 = """import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Set visualization style
plt.style.use('seaborn-v0_8-whitegrid' if 'seaborn-v0_8-whitegrid' in plt.style.available else 'default')
plt.rcParams['figure.figsize'] = (10, 6)
plt.rcParams['font.size'] = 10

# Load dataset
df = pd.read_csv('../data/synthetic_applicants.csv')
print(f"Dataset Loaded Successfully! Shape: {df.shape}")
df.head()
"""

# Code cell 2: Dataset Overview & Missing Values
c2 = """# Data Types & Missing Value Audit
missing_summary = pd.DataFrame({
    'Missing_Count': df.isnull().sum(),
    'Missing_Percentage': (df.isnull().sum() / len(df)) * 100
})
print("=== MISSING VALUE SUMMARY ===")
print(missing_summary[missing_summary['Missing_Count'] > 0])
"""

# Code cell 3: Target & Demographic Distribution
c3 = """# Target Repayment Distribution
fig, axes = plt.subplots(1, 3, figsize=(18, 5))

# 1. Target Repayment Pie Chart
target_counts = df['target_repayment'].value_counts()
axes[0].pie(target_counts, labels=['Repaid (1)', 'Defaulted (0)'], autopct='%1.1f%%', colors=['#10b981', '#ef4444'], startangle=90)
axes[0].set_title("Target Repayment Outcome Distribution")

# 2. Gender Distribution
sns.countplot(data=df, x='gender', hue='target_repayment', palette=['#ef4444', '#10b981'], ax=axes[1])
axes[1].set_title("Repayment Status by Gender")

# 3. Region Distribution
sns.countplot(data=df, x='region', hue='target_repayment', palette=['#ef4444', '#10b981'], ax=axes[2])
axes[2].set_title("Repayment Status by Region")

plt.tight_layout()
plt.savefig('eda_demographics.png', dpi=150)
plt.show()
"""

# Code cell 4: Income & Transaction Distribution Analysis
c4 = """# Income & Transaction Volume Distributions (Log-Normal Analysis)
fig, axes = plt.subplots(2, 2, figsize=(16, 10))

# Monthly Income Distribution
sns.histplot(df['monthly_income'], kde=True, ax=axes[0, 0], color='#0284c7', bins=40)
axes[0, 0].set_title("Monthly Income Distribution ($USD)")

# Log Monthly Income Distribution
sns.histplot(np.log1p(df['monthly_income']), kde=True, ax=axes[0, 1], color='#0369a1', bins=40)
axes[0, 1].set_title("Log(Monthly Income) Distribution")

# Monthly Transaction Volume Distribution
sns.histplot(df['monthly_transaction_volume'], kde=True, ax=axes[1, 0], color='#8b5cf6', bins=40)
axes[1, 0].set_title("Monthly Transaction Volume ($USD)")

# Transaction Count vs Repayment Status
sns.boxplot(data=df, x='target_repayment', y='monthly_transaction_count', palette=['#ef4444', '#10b981'], ax=axes[1, 1])
axes[1, 1].set_title("Transaction Count by Repayment Status")
axes[1, 1].set_xticklabels(['Defaulted (0)', 'Repaid (1)'])

plt.tight_layout()
plt.savefig('eda_income_transactions.png', dpi=150)
plt.show()
"""

# Code cell 5: Payment Punctuality & Business Metrics
c5 = """# Payment Punctuality & Business Tenure Analysis
df['punctuality_ratio'] = df['utility_on_time_count'] / df['utility_bill_count']

fig, axes = plt.subplots(1, 2, figsize=(16, 5))

# Punctuality Ratio Boxplot
sns.boxplot(data=df.dropna(subset=['punctuality_ratio']), x='target_repayment', y='punctuality_ratio', palette=['#ef4444', '#10b981'], ax=axes[0])
axes[0].set_title("Utility Payment Punctuality Ratio vs Repayment Status")
axes[0].set_xticklabels(['Defaulted (0)', 'Repaid (1)'])

# Business Months vs Repayment
sns.violinplot(data=df[df['business_months'] > 0], x='target_repayment', y='business_months', palette=['#ef4444', '#10b981'], ax=axes[1])
axes[1].set_title("Micro-Business Tenure (Months) vs Repayment Status")
axes[1].set_xticklabels(['Defaulted (0)', 'Repaid (1)'])

plt.tight_layout()
plt.savefig('eda_punctuality_business.png', dpi=150)
plt.show()
"""

# Code cell 6: Correlation Heatmap
c6 = """# Feature Correlation Matrix
num_cols = df.select_dtypes(include=[np.number]).columns
corr_matrix = df[num_cols].corr()

plt.figure(figsize=(12, 10))
sns.heatmap(corr_matrix, annot=True, fmt='.2f', cmap='coolwarm', vmin=-1, vmax=1, linewidths=0.5)
plt.title("Numerical Feature Correlation Matrix & Target Relationships")
plt.tight_layout()
plt.savefig('eda_correlation_matrix.png', dpi=150)
plt.show()
"""

nb.cells = [
    nbf.v4.new_markdown_cell(m1),
    nbf.v4.new_code_cell(c1),
    nbf.v4.new_code_cell(c2),
    nbf.v4.new_code_cell(c3),
    nbf.v4.new_code_cell(c4),
    nbf.v4.new_code_cell(c5),
    nbf.v4.new_code_cell(c6),
]

import os
os.makedirs('notebooks', exist_ok=True)
with open('notebooks/01_exploratory_analysis.ipynb', 'w', encoding='utf-8') as f:
    nbf.write(nb, f)

print("Notebook 01_exploratory_analysis.ipynb created successfully!")
