"""Initial schema creation for CreditBridge tables

Revision ID: 001_initial_schema
Revises: 
Create Date: 2026-08-19 01:10:00.000000

"""
from alembic import op
import sqlalchemy as sa

revision = '001_initial_schema'
down_revision = None
branch_labels = None
depends_on = None

def upgrade() -> None:
    # 1. Applicants Table
    op.create_table(
        'applicants',
        sa.Column('id', sa.Integer(), nullable=False, primary_key=True),
        sa.Column('applicant_id', sa.String(length=50), nullable=False),
        sa.Column('age', sa.Integer(), nullable=False),
        sa.Column('gender', sa.String(length=20), nullable=False),
        sa.Column('region', sa.String(length=30), nullable=False),
        sa.Column('income_bracket', sa.String(length=30), nullable=False),
        sa.Column('monthly_income', sa.Float(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
    )
    op.create_index('ix_applicants_id', 'applicants', ['id'], unique=False)
    op.create_index('ix_applicants_applicant_id', 'applicants', ['applicant_id'], unique=True)

    # 2. Applications Table
    op.create_table(
        'applications',
        sa.Column('id', sa.Integer(), nullable=False, primary_key=True),
        sa.Column('applicant_db_id', sa.Integer(), sa.ForeignKey('applicants.id', ondelete='CASCADE'), nullable=False),
        sa.Column('utility_bill_count', sa.Float(), nullable=True),
        sa.Column('utility_on_time_count', sa.Float(), nullable=True),
        sa.Column('mobile_recharge_count', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('recharge_consistency', sa.Float(), nullable=False, server_default='0.0'),
        sa.Column('monthly_transaction_count', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('monthly_transaction_volume', sa.Float(), nullable=False, server_default='0.0'),
        sa.Column('transaction_volatility', sa.Float(), nullable=False, server_default='0.0'),
        sa.Column('business_months', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('inventory_purchase_frequency', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('income_growth', sa.Float(), nullable=False, server_default='0.0'),
        sa.Column('repayment_history', sa.Float(), nullable=True),
        sa.Column('status', sa.String(length=30), nullable=False, server_default='evaluated'),
        sa.Column('created_at', sa.DateTime(), nullable=False),
    )
    op.create_index('ix_applications_id', 'applications', ['id'], unique=False)
    op.create_index('ix_applications_applicant_db_id', 'applications', ['applicant_db_id'], unique=False)

    # 3. Predictions Table
    op.create_table(
        'predictions',
        sa.Column('id', sa.Integer(), nullable=False, primary_key=True),
        sa.Column('application_id', sa.Integer(), sa.ForeignKey('applications.id', ondelete='CASCADE'), nullable=False),
        sa.Column('repayment_probability', sa.Float(), nullable=False),
        sa.Column('model_version', sa.String(length=50), nullable=False, server_default='0.1.0'),
        sa.Column('created_at', sa.DateTime(), nullable=False),
    )
    op.create_index('ix_predictions_id', 'predictions', ['id'], unique=False)
    op.create_index('ix_predictions_application_id', 'predictions', ['application_id'], unique=True)

    # 4. Scores Table
    op.create_table(
        'scores',
        sa.Column('id', sa.Integer(), nullable=False, primary_key=True),
        sa.Column('application_id', sa.Integer(), sa.ForeignKey('applications.id', ondelete='CASCADE'), nullable=False),
        sa.Column('creditbridge_score', sa.Integer(), nullable=False),
        sa.Column('risk_category', sa.String(length=30), nullable=False),
        sa.Column('recommendation', sa.String(length=30), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
    )
    op.create_index('ix_scores_id', 'scores', ['id'], unique=False)
    op.create_index('ix_scores_application_id', 'scores', ['application_id'], unique=True)
    op.create_index('ix_scores_creditbridge_score', 'scores', ['creditbridge_score'], unique=False)

    # 5. Explanations Table
    op.create_table(
        'explanations',
        sa.Column('id', sa.Integer(), nullable=False, primary_key=True),
        sa.Column('application_id', sa.Integer(), sa.ForeignKey('applications.id', ondelete='CASCADE'), nullable=False),
        sa.Column('top_positive_factors', sa.JSON(), nullable=False),
        sa.Column('top_negative_factors', sa.JSON(), nullable=False),
        sa.Column('feature_contributions', sa.JSON(), nullable=False),
        sa.Column('causality_disclaimer', sa.Text(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
    )
    op.create_index('ix_explanations_id', 'explanations', ['id'], unique=False)
    op.create_index('ix_explanations_application_id', 'explanations', ['application_id'], unique=True)

    # 6. Fairness Results Table
    op.create_table(
        'fairness_results',
        sa.Column('id', sa.Integer(), nullable=False, primary_key=True),
        sa.Column('audit_date', sa.DateTime(), nullable=False),
        sa.Column('model_name', sa.String(length=100), nullable=False),
        sa.Column('metrics_json', sa.JSON(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
    )
    op.create_index('ix_fairness_results_id', 'fairness_results', ['id'], unique=False)

def downgrade() -> None:
    op.drop_table('fairness_results')
    op.drop_table('explanations')
    op.drop_table('scores')
    op.drop_table('predictions')
    op.drop_table('applications')
    op.drop_table('applicants')
