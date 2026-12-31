"""Versioned financial statements and tenant-scoped history."""
from alembic import op
from app.db.schema_v1 import TABLES, accounts
from app.financial.accounts_v1 import ACCOUNTS

revision = "0002"
down_revision = "0001"

GUARDS = {
    "financial_statements": """
    IF TG_OP='DELETE' THEN RAISE EXCEPTION 'revision deletion forbidden'; END IF;
    IF NOT EXISTS (SELECT FROM financial_periods WHERE id=NEW.period_id
                   AND business_id=NEW.business_id AND status='open')
       OR NOT EXISTS (SELECT FROM businesses WHERE id=NEW.business_id AND base_currency=NEW.currency)
    THEN RAISE EXCEPTION 'closed or invalid context'; END IF;
    IF TG_OP='INSERT' THEN
        IF NEW.status <> 'draft' OR NEW.version<>1 OR NEW.created_by IS DISTINCT FROM actor
           OR NEW.reviewed_by IS NOT NULL OR NEW.submitted_by IS NOT NULL
           OR (NEW.previous_revision_id IS NOT NULL AND NOT EXISTS (
               SELECT FROM financial_statements WHERE id=NEW.previous_revision_id
               AND status IN ('approved','rejected')))
        THEN RAISE EXCEPTION 'invalid initial revision'; END IF;
    ELSE
        IF (to_jsonb(NEW) - ARRAY['updated_at','version','status','notes','submitted_by','submitted_at',
                'reviewed_by','reviewed_at','review_reason','previous_number'])
           IS DISTINCT FROM (to_jsonb(OLD) - ARRAY['updated_at','version','status','notes','submitted_by',
                'submitted_at','reviewed_by','reviewed_at','review_reason','previous_number'])
           OR NEW.version<>OLD.version+1
           OR (OLD.status<>'draft' AND NEW.notes IS DISTINCT FROM OLD.notes)
        THEN RAISE EXCEPTION 'immutable revision'; END IF;
        IF OLD.status='draft' AND NEW.status IN ('draft','submitted') THEN
            IF NEW.status='submitted' AND EXISTS (
                SELECT FROM account_definitions a WHERE a.statement_type=NEW.statement_type
                AND a.taxonomy_version=NEW.taxonomy_version AND a.required AND NOT EXISTS (
                    SELECT FROM statement_line_items l WHERE l.statement_id=NEW.id AND l.account_definition_id=a.id))
            THEN RAISE EXCEPTION 'missing component'; END IF;
            IF NEW.status='submitted' AND (NEW.submitted_by IS DISTINCT FROM actor OR NEW.submitted_at IS NULL)
            THEN RAISE EXCEPTION 'invalid submitter'; END IF;
        ELSIF OLD.status='submitted' AND NEW.status IN ('approved','rejected') AND manager THEN
            IF NEW.reviewed_by IS DISTINCT FROM actor OR NEW.reviewed_at IS NULL
               OR (NEW.status='rejected' AND coalesce(trim(NEW.review_reason),'')='')
               OR (NEW.submitted_by,NEW.submitted_at) IS DISTINCT FROM (OLD.submitted_by,OLD.submitted_at)
            THEN RAISE EXCEPTION 'invalid reviewer'; END IF;
        ELSIF OLD.status='approved' AND NEW.status='superseded' AND manager THEN
            IF (NEW.reviewed_by,NEW.reviewed_at,NEW.review_reason,NEW.submitted_by,NEW.submitted_at)
              IS DISTINCT FROM (OLD.reviewed_by,OLD.reviewed_at,OLD.review_reason,OLD.submitted_by,OLD.submitted_at)
              OR NOT EXISTS (SELECT FROM financial_statements WHERE series_id=OLD.series_id
                             AND status='submitted' AND revision_number>OLD.revision_number)
            THEN RAISE EXCEPTION 'invalid replacement'; END IF;
        ELSE RAISE EXCEPTION 'invalid transition'; END IF;
    END IF;
    """,
    "statement_line_items": """
    IF TG_OP='UPDATE' AND (NEW.statement_id,NEW.account_definition_id,NEW.id,NEW.created_at)
        IS DISTINCT FROM (OLD.statement_id,OLD.account_definition_id,OLD.id,OLD.created_at)
    THEN RAISE EXCEPTION 'immutable line identity'; END IF;
    IF NOT EXISTS (SELECT FROM financial_statements s JOIN financial_periods p ON s.period_id=p.id
        WHERE s.id=CASE WHEN TG_OP='DELETE' THEN OLD.statement_id ELSE NEW.statement_id END
        AND s.status='draft' AND p.status='open')
    THEN RAISE EXCEPTION 'immutable content'; END IF;
    IF TG_OP<>'DELETE' AND NOT EXISTS (SELECT FROM account_definitions a WHERE a.id=NEW.account_definition_id
        AND (NEW.state<>'not_applicable' OR a.allow_na) AND (NEW.amount IS NULL OR NEW.amount>=0 OR a.signed))
    THEN RAISE EXCEPTION 'invalid account value'; END IF;
    """,
}


def upgrade():
    op.create_unique_constraint("uq_period_tenant", "financial_periods", ["business_id", "id"])
    db = op.get_bind()
    for table in TABLES:
        table.create(db)
    db.execute(accounts.insert(), list(ACCOUNTS.values()))
    for table, body in GUARDS.items():
        op.execute(f"""
        CREATE FUNCTION guard_{table}() RETURNS trigger LANGUAGE plpgsql SET search_path=pg_catalog,public AS $$
        DECLARE actor uuid := nullif(current_setting('afi.actor',true),'')::uuid;
                tenant uuid; manager boolean;
        BEGIN
          tenant := CASE WHEN TG_OP='DELETE' THEN OLD.business_id ELSE NEW.business_id END;
          PERFORM FROM businesses WHERE id=tenant FOR UPDATE;
          SELECT role IN ('owner','admin') INTO manager FROM business_memberships
             WHERE business_id=tenant AND user_id=actor AND role<>'viewer';
          IF NOT FOUND THEN RAISE EXCEPTION 'financial writer required'; END IF;
          {body}
          IF TG_OP='DELETE' THEN RETURN OLD; END IF;
          RETURN NEW;
        END $$;
        CREATE TRIGGER protect BEFORE INSERT OR UPDATE OR DELETE ON {table}
          FOR EACH ROW EXECUTE FUNCTION guard_{table}();
        """)
    op.execute("""
    CREATE FUNCTION verify_successor() RETURNS trigger LANGUAGE plpgsql SET search_path=pg_catalog,public AS $$
    BEGIN
      IF NOT EXISTS (SELECT FROM financial_statements WHERE series_id=NEW.series_id
                     AND revision_number>NEW.revision_number AND status='approved')
      THEN RAISE EXCEPTION 'missing approved successor'; END IF;
      RETURN NULL;
    END $$;
    CREATE CONSTRAINT TRIGGER replacement AFTER UPDATE ON financial_statements
      DEFERRABLE INITIALLY DEFERRED FOR EACH ROW WHEN (NEW.status='superseded')
      EXECUTE FUNCTION verify_successor();

    CREATE FUNCTION require_financial_event() RETURNS trigger LANGUAGE plpgsql SET search_path=pg_catalog,public AS $$
    BEGIN
      IF NOT EXISTS (SELECT FROM financial_audit_events
                     WHERE business_id=NEW.business_id AND resource_id=NEW.id
                     AND new_status=NEW.status AND previous_status=OLD.status
                     AND actor_id=nullif(current_setting('afi.actor',true),'')::uuid
                     AND created_at=transaction_timestamp()
                     AND (TG_TABLE_NAME <> 'financial_periods' OR NEW.status<>'open'
                          OR (action='period_reopened' AND reason=current_setting('afi.reason',true))))
      THEN RAISE EXCEPTION 'lifecycle audit required'; END IF;
      RETURN NULL;
    END $$;
    CREATE CONSTRAINT TRIGGER lifecycle AFTER UPDATE ON financial_statements
      DEFERRABLE INITIALLY DEFERRED FOR EACH ROW WHEN (NEW.status<>OLD.status)
      EXECUTE FUNCTION require_financial_event();
    CREATE CONSTRAINT TRIGGER lifecycle AFTER UPDATE ON financial_periods
      DEFERRABLE INITIALLY DEFERRED FOR EACH ROW WHEN (NEW.status<>OLD.status)
      EXECUTE FUNCTION require_financial_event();

    CREATE FUNCTION preserve_context() RETURNS trigger LANGUAGE plpgsql SET search_path=pg_catalog,public AS $$
    BEGIN
      IF TG_TABLE_NAME='businesses' THEN
        IF OLD.base_currency<>NEW.base_currency AND EXISTS (
          SELECT FROM financial_statements WHERE business_id=OLD.id)
        THEN RAISE EXCEPTION 'currency frozen'; END IF;
      ELSE
        IF (OLD.start_date,OLD.end_date) IS DISTINCT FROM (NEW.start_date,NEW.end_date)
           AND EXISTS (SELECT FROM financial_statements WHERE period_id=OLD.id)
        THEN RAISE EXCEPTION 'dates frozen'; END IF;
        IF OLD.status='open' AND NEW.status='closed' AND EXISTS (
           SELECT FROM financial_statements WHERE period_id=OLD.id AND status IN ('draft','submitted'))
        THEN RAISE EXCEPTION 'pending revision'; END IF;
        IF OLD.status='closed' AND (NEW.status<>'open' OR NOT EXISTS (
          SELECT FROM business_memberships WHERE business_id=OLD.business_id AND role='owner'
            AND user_id=nullif(current_setting('afi.actor',true),'')::uuid)
          OR coalesce(trim(current_setting('afi.reason',true)),'')='')
        THEN RAISE EXCEPTION 'owner and reason required'; END IF;
      END IF;
      RETURN NEW;
    END $$;
    CREATE TRIGGER freeze_context BEFORE UPDATE ON businesses FOR EACH ROW EXECUTE FUNCTION preserve_context();
    CREATE TRIGGER freeze_context BEFORE UPDATE ON financial_periods FOR EACH ROW EXECUTE FUNCTION preserve_context();

    CREATE FUNCTION forbid_history_change() RETURNS trigger LANGUAGE plpgsql AS $$
    BEGIN RAISE EXCEPTION 'immutable history'; END $$;
    CREATE TRIGGER frozen BEFORE UPDATE OR DELETE ON account_definitions
      FOR EACH ROW EXECUTE FUNCTION forbid_history_change();
    CREATE TRIGGER frozen BEFORE UPDATE OR DELETE ON financial_audit_events
      FOR EACH ROW EXECUTE FUNCTION forbid_history_change();
    CREATE TRIGGER frozen BEFORE UPDATE OR DELETE ON statement_validation_results
      FOR EACH ROW EXECUTE FUNCTION forbid_history_change();
    """)


def downgrade():
    op.execute("DROP TRIGGER lifecycle ON financial_periods")
    op.execute("DROP TRIGGER freeze_context ON businesses; DROP TRIGGER freeze_context ON financial_periods")
    for table in reversed(TABLES):
        table.drop(op.get_bind())
    for function in ["preserve_context", "verify_successor", "forbid_history_change", "require_financial_event",
                     "guard_financial_statements", "guard_statement_line_items"]:
        op.execute(f"DROP FUNCTION {function}()")
    op.drop_constraint("uq_period_tenant", "financial_periods", type_="unique")
