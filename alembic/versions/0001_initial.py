"""initial schema

Revision ID: 0001_initial
Revises:
Create Date: 2026-05-29 00:00:00.000000
"""

from alembic import op
import sqlalchemy as sa

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "geos",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("country_code", sa.String(length=8), nullable=False),
        sa.Column("language", sa.String(length=16), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_geos_country_code"), "geos", ["country_code"], unique=False)
    op.create_table(
        "sources",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("geo_id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(length=180), nullable=False),
        sa.Column("url", sa.String(length=1000), nullable=False),
        sa.Column("source_type", sa.Enum("top_media", "local_media", "tabloid", "rss", "twitter", "tiktok", "telegram", "forum", "other", name="sourcetype"), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["geo_id"], ["geos.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_sources_geo_id"), "sources", ["geo_id"], unique=False)
    op.create_table(
        "info_reasons",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("geo_id", sa.Integer(), nullable=False),
        sa.Column("source_id", sa.Integer(), nullable=True),
        sa.Column("title", sa.String(length=500), nullable=False),
        sa.Column("normalized_title", sa.String(length=500), nullable=False),
        sa.Column("source_url", sa.String(length=1000), nullable=False),
        sa.Column("published_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("category", sa.Enum("economy", "politics", "social", "celebrity", "scandal", "banks_taxes", "prices_salaries", "viral", "fears", "other", name="infocategory"), nullable=False),
        sa.Column("short_description", sa.Text(), nullable=False),
        sa.Column("emotional_trigger", sa.Enum("money", "crisis", "opportunity", "fear", "trust", "conflict", "curiosity", "other", name="emotionaltrigger"), nullable=False),
        sa.Column("relevance_period", sa.Enum("urgent_24_48h", "week", "evergreen", name="relevanceperiod"), nullable=False),
        sa.Column("raw_content", sa.Text(), nullable=False),
        sa.Column("reliability_score", sa.Float(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["geo_id"], ["geos.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["source_id"], ["sources.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("geo_id", "normalized_title", name="uq_info_reasons_geo_normalized_title"),
        sa.UniqueConstraint("source_url", name="uq_info_reasons_source_url"),
    )
    op.create_index(op.f("ix_info_reasons_geo_id"), "info_reasons", ["geo_id"], unique=False)
    op.create_table(
        "reports",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("geo_id", sa.Integer(), nullable=False),
        sa.Column("generated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("period_start", sa.DateTime(timezone=True), nullable=False),
        sa.Column("period_end", sa.DateTime(timezone=True), nullable=False),
        sa.Column("responsible_lead", sa.String(), nullable=False),
        sa.Column("previous_report_id", sa.Integer(), nullable=True),
        sa.Column("markdown_content", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["geo_id"], ["geos.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["previous_report_id"], ["reports.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_reports_geo_id"), "reports", ["geo_id"], unique=False)
    op.create_table(
        "angles",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("info_reason_id", sa.Integer(), nullable=False),
        sa.Column("angle_text", sa.Text(), nullable=False),
        sa.Column("offer_connection", sa.Text(), nullable=False),
        sa.Column("audience_pain", sa.Text(), nullable=False),
        sa.Column("creative_type", sa.Enum("news", "emotional", "exposure", "personal_story", "analytical", "other", name="creativetype"), nullable=False),
        sa.Column("testing_priority", sa.Enum("A", "B", "C", name="testingpriority"), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["info_reason_id"], ["info_reasons.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_angles_info_reason_id"), "angles", ["info_reason_id"], unique=False)
    op.create_table(
        "risk_assessments",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("info_reason_id", sa.Integer(), nullable=False),
        sa.Column("legal_risk", sa.String(length=50), nullable=False),
        sa.Column("platform_ban_risk", sa.String(length=50), nullable=False),
        sa.Column("audience_negative_risk", sa.String(length=50), nullable=False),
        sa.Column("reputation_risk", sa.String(length=50), nullable=False),
        sa.Column("expiration_risk", sa.String(length=50), nullable=False),
        sa.Column("risk_summary", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["info_reason_id"], ["info_reasons.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("info_reason_id"),
    )
    op.create_table(
        "headlines",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("angle_id", sa.Integer(), nullable=False),
        sa.Column("text", sa.String(length=500), nullable=False),
        sa.Column("format", sa.Enum("question", "shock", "number", "quote", "intrigue", "benefit", "fear", "other", name="headlineformat"), nullable=False),
        sa.Column("length_chars", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["angle_id"], ["angles.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_headlines_angle_id"), "headlines", ["angle_id"], unique=False)
    op.create_table(
        "feedback",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("report_id", sa.Integer(), nullable=False),
        sa.Column("angle_id", sa.Integer(), nullable=False),
        sa.Column("status", sa.Enum("worked", "not_worked", "pending", "rejected", name="feedbackstatus"), nullable=False),
        sa.Column("comment", sa.Text(), nullable=False),
        sa.Column("result_metric", sa.Float(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["angle_id"], ["angles.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["report_id"], ["reports.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_feedback_angle_id"), "feedback", ["angle_id"], unique=False)
    op.create_index(op.f("ix_feedback_report_id"), "feedback", ["report_id"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_feedback_report_id"), table_name="feedback")
    op.drop_index(op.f("ix_feedback_angle_id"), table_name="feedback")
    op.drop_table("feedback")
    op.drop_index(op.f("ix_headlines_angle_id"), table_name="headlines")
    op.drop_table("headlines")
    op.drop_table("risk_assessments")
    op.drop_index(op.f("ix_angles_info_reason_id"), table_name="angles")
    op.drop_table("angles")
    op.drop_index(op.f("ix_reports_geo_id"), table_name="reports")
    op.drop_table("reports")
    op.drop_index(op.f("ix_info_reasons_geo_id"), table_name="info_reasons")
    op.drop_table("info_reasons")
    op.drop_index(op.f("ix_sources_geo_id"), table_name="sources")
    op.drop_table("sources")
    op.drop_index(op.f("ix_geos_country_code"), table_name="geos")
    op.drop_table("geos")
