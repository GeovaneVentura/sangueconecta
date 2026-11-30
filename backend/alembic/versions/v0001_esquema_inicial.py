"""Criação do esquema inicial do SangueConecta (7 tabelas do MVP).

Revision ID: 0001_esquema_inicial
Revises:
Create Date: 2026-11-30 16:00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

from app.core.constants import (
    PERFIS_USUARIO,
    RESULTADOS_MARCADOR,
    STATUS_BOLSA,
    TIPOS_EVENTO,
    TIPOS_SANGUINEOS,
    VOLUME_MAXIMO_ML,
    VOLUME_MINIMO_ML,
    format_sql_in,
)

revision: str = "0001_esquema_inicial"
down_revision: str | Sequence[str] | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def _criar_hemocentros_e_usuarios() -> None:
    op.create_table(
        "hemocentros",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("nome", sa.String(length=120), nullable=False),
        sa.Column("cidade", sa.String(length=100), nullable=False),
        sa.Column("ativo", sa.Boolean(), nullable=False),
        sa.Column("criado_em", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id", name="pk_hemocentros"),
        sa.UniqueConstraint("nome", name="uq_hemocentros_nome"),
    )
    op.create_table(
        "usuarios",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("hemocentro_id", sa.Integer(), nullable=False),
        sa.Column("nome", sa.String(length=120), nullable=False),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("senha_hash", sa.String(length=255), nullable=False),
        sa.Column("perfil", sa.String(length=20), nullable=False),
        sa.Column("ativo", sa.Boolean(), nullable=False),
        sa.Column("criado_em", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint(
            f"perfil IN ({format_sql_in(PERFIS_USUARIO)})",
            name="perfil_valido",
        ),
        sa.ForeignKeyConstraint(
            ["hemocentro_id"],
            ["hemocentros.id"],
            name="fk_usuarios_hemocentro_id_hemocentros",
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id", name="pk_usuarios"),
        sa.UniqueConstraint("email", name="uq_usuarios_email"),
    )
    op.create_index("ix_usuarios_hemocentro_id", "usuarios", ["hemocentro_id"], unique=False)


def _criar_doadores_e_parametros() -> None:
    op.create_table(
        "doadores",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("codigo_doador", sa.String(length=20), nullable=False),
        sa.Column("nome", sa.String(length=120), nullable=False),
        sa.Column("tipo_sanguineo", sa.String(length=3), nullable=False),
        sa.Column("ativo", sa.Boolean(), nullable=False),
        sa.Column("criado_em", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint(
            f"tipo_sanguineo IN ({format_sql_in(TIPOS_SANGUINEOS)})",
            name="tipo_sanguineo_valido",
        ),
        sa.PrimaryKeyConstraint("id", name="pk_doadores"),
        sa.UniqueConstraint("codigo_doador", name="uq_doadores_codigo_doador"),
    )
    op.create_index("ix_doadores_nome", "doadores", ["nome"], unique=False)
    op.create_index("ix_doadores_tipo_sanguineo", "doadores", ["tipo_sanguineo"], unique=False)

    op.create_table(
        "parametros_estoque",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("hemocentro_id", sa.Integer(), nullable=False),
        sa.Column("tipo_sanguineo", sa.String(length=3), nullable=False),
        sa.Column("nivel_critico", sa.Integer(), nullable=False),
        sa.Column("nivel_baixo", sa.Integer(), nullable=False),
        sa.Column("atualizado_em", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("nivel_critico >= 0", name="nivel_critico_nao_negativo"),
        sa.CheckConstraint("nivel_baixo > nivel_critico", name="nivel_baixo_maior_critico"),
        sa.CheckConstraint(
            f"tipo_sanguineo IN ({format_sql_in(TIPOS_SANGUINEOS)})",
            name="tipo_sanguineo_valido",
        ),
        sa.ForeignKeyConstraint(
            ["hemocentro_id"],
            ["hemocentros.id"],
            name="fk_parametros_estoque_hemocentro_id_hemocentros",
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id", name="pk_parametros_estoque"),
        sa.UniqueConstraint("hemocentro_id", "tipo_sanguineo", name="hemocentro_tipo"),
    )


def _criar_bolsas() -> None:
    op.create_table(
        "bolsas_sangue",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("codigo_unico", sa.String(length=24), nullable=False),
        sa.Column("doador_id", sa.Integer(), nullable=False),
        sa.Column("hemocentro_id", sa.Integer(), nullable=False),
        sa.Column("registrado_por_id", sa.Integer(), nullable=False),
        sa.Column("tipo_sanguineo", sa.String(length=3), nullable=False),
        sa.Column("volume_ml", sa.Integer(), nullable=False),
        sa.Column("data_coleta", sa.DateTime(timezone=True), nullable=False),
        sa.Column("responsavel_coleta", sa.String(length=120), nullable=False),
        sa.Column("status", sa.String(length=20), nullable=False),
        sa.Column("bloqueada", sa.Boolean(), nullable=False),
        sa.Column("criado_em", sa.DateTime(timezone=True), nullable=False),
        sa.Column("atualizado_em", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint(
            f"tipo_sanguineo IN ({format_sql_in(TIPOS_SANGUINEOS)})",
            name="tipo_sanguineo_valido",
        ),
        sa.CheckConstraint(
            f"volume_ml >= {VOLUME_MINIMO_ML} AND volume_ml <= {VOLUME_MAXIMO_ML}",
            name="volume_ml_valido",
        ),
        sa.CheckConstraint(
            f"status IN ({format_sql_in(STATUS_BOLSA)})",
            name="status_valido",
        ),
        sa.CheckConstraint(
            "status <> 'DESCARTADA' OR bloqueada = true",
            name="descarte_bloqueado",
        ),
        sa.ForeignKeyConstraint(
            ["doador_id"],
            ["doadores.id"],
            name="fk_bolsas_sangue_doador_id_doadores",
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["hemocentro_id"],
            ["hemocentros.id"],
            name="fk_bolsas_sangue_hemocentro_id_hemocentros",
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["registrado_por_id"],
            ["usuarios.id"],
            name="fk_bolsas_sangue_registrado_por_id_usuarios",
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id", name="pk_bolsas_sangue"),
        sa.UniqueConstraint("codigo_unico", name="uq_bolsas_sangue_codigo_unico"),
    )
    op.create_index("ix_bolsas_sangue_doador_id", "bolsas_sangue", ["doador_id"], unique=False)
    op.create_index(
        "ix_bolsas_estoque",
        "bolsas_sangue",
        ["hemocentro_id", "status", "bloqueada", "tipo_sanguineo"],
        unique=False,
    )


def _criar_triagens_e_eventos() -> None:
    marcadores_in = format_sql_in(RESULTADOS_MARCADOR)
    op.create_table(
        "triagens_sorologicas",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("bolsa_id", sa.Integer(), nullable=False),
        sa.Column("operador_id", sa.Integer(), nullable=False),
        sa.Column("hiv", sa.String(length=10), nullable=False),
        sa.Column("hepatite_b", sa.String(length=10), nullable=False),
        sa.Column("hepatite_c", sa.String(length=10), nullable=False),
        sa.Column("sifilis", sa.String(length=10), nullable=False),
        sa.Column("chagas", sa.String(length=10), nullable=False),
        sa.Column("resultado_final", sa.String(length=20), nullable=False),
        sa.Column("observacoes", sa.String(length=500), nullable=True),
        sa.Column("realizada_em", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint(f"hiv IN ({marcadores_in})", name="hiv_valido"),
        sa.CheckConstraint(f"hepatite_b IN ({marcadores_in})", name="hepatite_b_valido"),
        sa.CheckConstraint(f"hepatite_c IN ({marcadores_in})", name="hepatite_c_valido"),
        sa.CheckConstraint(f"sifilis IN ({marcadores_in})", name="sifilis_valido"),
        sa.CheckConstraint(f"chagas IN ({marcadores_in})", name="chagas_valido"),
        sa.CheckConstraint(
            "resultado_final IN ('APTA', 'DESCARTADA')",
            name="resultado_final_valido",
        ),
        sa.ForeignKeyConstraint(
            ["bolsa_id"],
            ["bolsas_sangue.id"],
            name="fk_triagens_sorologicas_bolsa_id_bolsas_sangue",
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["operador_id"],
            ["usuarios.id"],
            name="fk_triagens_sorologicas_operador_id_usuarios",
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id", name="pk_triagens_sorologicas"),
        sa.UniqueConstraint("bolsa_id", name="uq_triagens_sorologicas_bolsa_id"),
    )
    op.create_index(
        "ix_triagens_sorologicas_operador_id",
        "triagens_sorologicas",
        ["operador_id"],
        unique=False,
    )

    op.create_table(
        "eventos_rastreabilidade",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("bolsa_id", sa.Integer(), nullable=False),
        sa.Column("tipo_evento", sa.String(length=40), nullable=False),
        sa.Column("descricao", sa.String(length=300), nullable=False),
        sa.Column(
            "detalhes_json",
            sa.JSON().with_variant(postgresql.JSONB(astext_type=sa.Text()), "postgresql"),
            nullable=False,
        ),
        sa.Column("ator_id", sa.Integer(), nullable=False),
        sa.Column("ator_nome", sa.String(length=120), nullable=False),
        sa.Column("ocorrido_em", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint(
            f"tipo_evento IN ({format_sql_in(TIPOS_EVENTO)})",
            name="tipo_evento_valido",
        ),
        sa.ForeignKeyConstraint(
            ["ator_id"],
            ["usuarios.id"],
            name="fk_eventos_rastreabilidade_ator_id_usuarios",
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["bolsa_id"],
            ["bolsas_sangue.id"],
            name="fk_eventos_rastreabilidade_bolsa_id_bolsas_sangue",
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id", name="pk_eventos_rastreabilidade"),
    )
    op.create_index(
        "ix_eventos_bolsa_cronologico",
        "eventos_rastreabilidade",
        ["bolsa_id", "ocorrido_em", "id"],
        unique=False,
    )


def upgrade() -> None:
    """Cria as 7 tabelas iniciais e seus índices."""
    _criar_hemocentros_e_usuarios()
    _criar_doadores_e_parametros()
    _criar_bolsas()
    _criar_triagens_e_eventos()


def downgrade() -> None:
    """Remove as 7 tabelas e seus índices na ordem inversa de dependência."""
    op.drop_index("ix_eventos_bolsa_cronologico", table_name="eventos_rastreabilidade")
    op.drop_table("eventos_rastreabilidade")
    op.drop_index("ix_triagens_sorologicas_operador_id", table_name="triagens_sorologicas")
    op.drop_table("triagens_sorologicas")
    op.drop_index("ix_bolsas_estoque", table_name="bolsas_sangue")
    op.drop_index("ix_bolsas_sangue_doador_id", table_name="bolsas_sangue")
    op.drop_table("bolsas_sangue")
    op.drop_table("parametros_estoque")
    op.drop_index("ix_doadores_tipo_sanguineo", table_name="doadores")
    op.drop_index("ix_doadores_nome", table_name="doadores")
    op.drop_table("doadores")
    op.drop_index("ix_usuarios_hemocentro_id", table_name="usuarios")
    op.drop_table("usuarios")
    op.drop_table("hemocentros")
