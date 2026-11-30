"""자격 항목(공인중개사, ADsP)을 소개 페이지에 넣는다.

데이터만 넣는 마이그레이션이다. 같은 이름의 자격이 이미 있으면 건너뛴다.
이후 수정·삭제는 관리자 > 소개 · 이력서에서 한다.

Revision ID: 0005_certs
Revises: 0004_v3
"""
from datetime import datetime

import sqlalchemy as sa
from alembic import op

revision = "0005_certs"
down_revision = "0004_v3"
branch_labels = None
depends_on = None

CERTS = [
    {"company": "공인중개사", "position": "합격", "start_date": "2008"},
    {"company": "ADsP (데이터분석 준전문가)", "position": "합격", "start_date": "2026"},
]


def upgrade():
    conn = op.get_bind()
    order = conn.execute(sa.text("SELECT COALESCE(MAX(sort_order), 0) FROM experience")).scalar() or 0
    now = datetime.utcnow()
    for cert in CERTS:
        exists = conn.execute(sa.text("SELECT 1 FROM experience WHERE kind = 'cert' AND company = :c"),
                              {"c": cert["company"]}).first()
        if exists:
            continue
        order += 1
        conn.execute(
            sa.text("INSERT INTO experience (company, position, start_date, kind, sort_order, created_at, updated_at) "
                    "VALUES (:company, :position, :start_date, 'cert', :sort_order, :now, :now)"),
            {**cert, "sort_order": order, "now": now},
        )


def downgrade():
    conn = op.get_bind()
    for cert in CERTS:
        conn.execute(sa.text("DELETE FROM experience WHERE kind = 'cert' AND company = :c"), {"c": cert["company"]})
