import unittest
from unittest.mock import Mock, call

from sqlalchemy.exc import SQLAlchemyError

from agent.sql_runner import run_sql_with_repair
from tools.sql_validator import validate_sql


class SQLRunnerTests(unittest.TestCase):
    def test_repairs_after_execution_error(self):
        bad =  "select firtname From Customer"
        fixed = "select FirstName from Customer"

        db = Mock()
        db.run.side_effect = [SQLAlchemyError("no such column: firtname"), "查询结果"]
        repair = Mock(return_value=fixed)
        validator =  Mock(wraps=validate_sql)

        result = run_sql_with_repair(question="查询客户名字", schema= "Customer(FirstName)", initial_sql=bad,
                            allowed_tables={"Customer"}, db=db, repair_fn = repair, validate_fn = validator)

        self.assertEqual(result, "查询结果")
        self.assertEqual([call.args[0] for call in validator.call_args_list],[bad, fixed])
        self.assertEqual(db.run.call_count, 2)
        self.assertEqual(repair.call_count, 1)