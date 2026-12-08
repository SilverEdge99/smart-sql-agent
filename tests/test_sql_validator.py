import unittest

from tools.sql_validator import validate_sql


class SQLValidatorTests(unittest.TestCase):
    def test_allows_selected_table(self):
        sql = "select Firstname from customer"
        self.assertEqual(validate_sql(sql, {"customer"}), sql)

    def test_rejects_unselected_table(self):
        with self.assertRaisesRegex(ValueError, "Table is not allowed: Employee"):
            validate_sql("SELECT * FROM Employee", {"Customer"})

    def test_allows_cte_using_selected_table(self):
        sql = ("with c as (select firtname from customer) select * from c")
        self.assertEqual(validate_sql(sql, {"Customer"}), sql)

    def test_rejects_cte_using_unselected_table(self):
        sql = "WITH c AS (SELECT * FROM Employee) SELECT * FROM c"
        with self.assertRaisesRegex(ValueError, "Table is not allowed: Employee"):
            validate_sql(sql, {"Customer"})

    def test_allows_mixed_case_table_name(self):
        sql = "select FirstName From cusToMer"
        self.assertEqual(validate_sql(sql, {"customer"}), sql)

if __name__ == '__main__':
    unittest.main()
