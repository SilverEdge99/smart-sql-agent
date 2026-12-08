from sqlalchemy.exc import SQLAlchemyError


def run_sql_with_repair(*, question, schema, initial_sql, allowed_tables, db, repair_fn, validate_fn, max_attempts=3):
    current_sql = initial_sql

    for attempt in range(1, max_attempts + 1):
        try:
            check_sql = validate_fn(current_sql, allowed_tables)
            return db.run(check_sql)
        except (ValueError, SQLAlchemyError) as  error:
            if attempt == max_attempts:
                raise RuntimeError("SQL 自动修复失败") from error

            current_sql = repair_fn(question = question, schema = schema,  previous_sql = current_sql, error_message = str(error))
