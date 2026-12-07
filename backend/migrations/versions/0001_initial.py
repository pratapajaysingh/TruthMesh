"""Initial migration - create all tables.

Revision ID: 0001
Revises:
Create Date: 2024-12-04
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = '0001'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Users table
    op.create_table(
        'users',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('auth_subject', sa.String(255), nullable=False),
        sa.Column('email', sa.String(255), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('auth_subject'),
        sa.UniqueConstraint('email'),
    )
    op.create_index('ix_users_auth_subject', 'users', ['auth_subject'])
    op.create_index('ix_users_email', 'users', ['email'])

    # Reports table
    op.create_table(
        'reports',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('parent_report_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('version', sa.Integer(), nullable=False, default=1),
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('policy', sa.String(50), nullable=False, default='academic'),
        sa.Column('release_status', sa.Enum('pass', 'review', 'blocked', name='release_status_enum'), nullable=False, default='review'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['parent_report_id'], ['reports.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('ix_reports_user_id', 'reports', ['user_id'])
    op.create_index('ix_reports_parent_report_id', 'reports', ['parent_report_id'])
    op.create_index('ix_reports_user_created', 'reports', ['user_id', 'created_at'])

    # Jobs table
    op.create_table(
        'jobs',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('report_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('status', sa.Enum('queued', 'running', 'completed', 'failed', name='job_status_enum'), nullable=False, default='queued'),
        sa.Column('stage', sa.Enum('ingesting', 'extracting_claims', 'routing_checks', 'running_validators', 'aggregating', 'persisting', 'completed', 'failed', name='job_stage_enum'), nullable=False, default='ingesting'),
        sa.Column('error', sa.Text(), nullable=True),
        sa.Column('retry_count', sa.Integer(), nullable=False, default=0),
        sa.Column('max_retries', sa.Integer(), nullable=False, default=3),
        sa.Column('checks', postgresql.ARRAY(sa.String()), nullable=False, default=[]),
        sa.Column('started_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('completed_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['report_id'], ['reports.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('ix_jobs_report_id', 'jobs', ['report_id'])
    op.create_index('ix_jobs_status', 'jobs', ['status'])
    op.create_index('ix_jobs_report_status', 'jobs', ['report_id', 'status'])
    op.create_index('ix_jobs_status_created', 'jobs', ['status', 'created_at'])

    # Claims table
    op.create_table(
        'claims',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('report_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('claim_text', sa.Text(), nullable=False),
        sa.Column('category', sa.Enum('factual', 'numerical', 'causal', 'citation', name='claim_category_enum'), nullable=False),
        sa.Column('page', sa.Integer(), nullable=True),
        sa.Column('span_start', sa.Integer(), nullable=True),
        sa.Column('span_end', sa.Integer(), nullable=True),
        sa.Column('status', sa.Enum('pass', 'fail', 'review', 'insufficient_evidence', name='claim_status_enum'), nullable=False, default='insufficient_evidence'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['report_id'], ['reports.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('ix_claims_report_id', 'claims', ['report_id'])
    op.create_index('ix_claims_report_status', 'claims', ['report_id', 'status'])
    op.create_index('ix_claims_report_category', 'claims', ['report_id', 'category'])
    # Sources table
    op.create_table(
        'sources',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('doi', sa.String(255), nullable=True),
        sa.Column('canonical_url', sa.Text(), nullable=True),
        sa.Column('title', sa.Text(), nullable=True),
        sa.Column('authors', postgresql.ARRAY(sa.String()), nullable=False, default=[]),
        sa.Column('published_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('retrieved_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('content_hash', sa.String(64), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('doi', name='uq_sources_doi'),
        sa.UniqueConstraint('canonical_url', name='uq_sources_url'),
    )
    op.create_index('ix_sources_doi', 'sources', ['doi'])
    op.create_index('ix_sources_canonical_url', 'sources', ['canonical_url'])
    op.create_index('ix_sources_content_hash', 'sources', ['content_hash'])
    op.create_index('ix_sources_doi_retrieved', 'sources', ['doi', 'retrieved_at'])

    # Evidence table
    op.create_table(
        'evidence',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('claim_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('source_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('excerpt', sa.Text(), nullable=False),
        sa.Column('relationship', sa.Enum('supports', 'contradicts', 'insufficient', name='evidence_relationship_enum'), nullable=False),
        sa.Column('limitations', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['claim_id'], ['claims.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['source_id'], ['sources.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('ix_evidence_claim_id', 'evidence', ['claim_id'])
    op.create_index('ix_evidence_source_id', 'evidence', ['source_id'])
    op.create_index('ix_evidence_claim_relationship', 'evidence', ['claim_id', 'relationship'])
    op.create_index('ix_evidence_source_claim', 'evidence', ['source_id', 'claim_id'])

    # Test results table
    op.create_table(
        'test_results',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('claim_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('test_type', sa.Enum('citation', 'numerical', 'evidence', 'causal', 'deduplication', name='test_type_enum'), nullable=False),
        sa.Column('status', sa.Enum('pass', 'fail', 'insufficient_evidence', 'not_applicable', 'error', name='test_status_enum'), nullable=False),
        sa.Column('rationale', sa.Text(), nullable=False),
        sa.Column('details', postgresql.JSON(), nullable=False, default={}),
        sa.Column('evidence_ids', postgresql.ARRAY(sa.String()), nullable=False, default=[]),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['claim_id'], ['claims.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('ix_test_results_claim_id', 'test_results', ['claim_id'])
    op.create_index('ix_test_results_claim_type', 'test_results', ['claim_id', 'test_type'])
    op.create_index('ix_test_results_status', 'test_results', ['status'])

    # API Keys table
    op.create_table(
        'api_keys',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('key_hash', sa.String(64), nullable=False),
        sa.Column('key_prefix', sa.String(8), nullable=False),
        sa.Column('scopes', postgresql.ARRAY(sa.String()), nullable=False, default=[]),
        sa.Column('name', sa.String(100), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('revoked_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('last_used_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('key_hash'),
    )
    op.create_index('ix_api_keys_user_id', 'api_keys', ['user_id'])
    op.create_index('ix_api_keys_user_revoked', 'api_keys', ['user_id', 'revoked_at'])


def downgrade() -> None:
    op.drop_table('api_keys')
    op.drop_table('test_results')
    op.drop_table('evidence')
    op.drop_table('sources')
    op.drop_table('claims')
    op.drop_table('jobs')
    op.drop_table('reports')
    op.drop_table('users')

    # Drop enums
    op.execute("DROP TYPE IF EXISTS release_status_enum")
    op.execute("DROP TYPE IF EXISTS job_status_enum")
    op.execute("DROP TYPE IF EXISTS job_stage_enum")
    op.execute("DROP TYPE IF EXISTS claim_category_enum")
    op.execute("DROP TYPE IF EXISTS claim_status_enum")
    op.execute("DROP TYPE IF EXISTS evidence_relationship_enum")
    op.execute("DROP TYPE IF EXISTS test_type_enum")
    op.execute("DROP TYPE IF EXISTS test_status_enum")