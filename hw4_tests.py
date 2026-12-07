import unittest
import hw4
from data import CountyDemographics


def make_county(name: str, state: str, pop: float, bachelors: float,
                high_school: float, hispanic: float,
                poverty: float) -> CountyDemographics:
    return CountyDemographics(
        age={"Percent 65 and Older": 15.0, "Percent Under 18 Years": 20.0,
             "Percent Under 5 Years": 5.0},
        county=name,
        education={"Bachelor's Degree or Higher": bachelors,
                   "High School or Higher": high_school},
        ethnicities={"Hispanic or Latino": hispanic},
        income={"Persons Below Poverty Level": poverty},
        population={"2014 Population": pop},
        state=state)


A = make_county("A County", "CA", 1000, 50.0, 90.0, 40.0, 10.0)
B = make_county("B County", "CA", 3000, 20.0, 70.0, 60.0, 30.0)
C = make_county("C County", "OR", 0, 60.0, 95.0, 10.0, 5.0)
COUNTIES = [A, B, C]
BACH = "Education.Bachelor's Degree or Higher"
HS = "Education.High School or Higher"
HISP = "Ethnicities.Hispanic or Latino"
POV = "Income.Persons Below Poverty Level"


class TestParseNumber(unittest.TestCase):
    def test_float(self):
        self.assertAlmostEqual(hw4.parse_number("60"), 60.0)

    def test_decimal(self):
        self.assertAlmostEqual(hw4.parse_number(" 12.5 "), 12.5)

    def test_invalid(self):
        self.assertRaises(hw4.OperationError, hw4.parse_number, "abc")


class TestValidateField(unittest.TestCase):
    def test_valid(self):
        self.assertEqual(hw4.validate_field(BACH), BACH)

    def test_case_sensitive(self):
        self.assertRaises(hw4.OperationError, hw4.validate_field,
                          "education.Bachelor's Degree or Higher")


class TestParseOperation(unittest.TestCase):
    def test_display(self):
        self.assertEqual(hw4.parse_operation("display\n"), ("display", []))

    def test_filter_gt(self):
        self.assertEqual(hw4.parse_operation(f"  filter-gt:{BACH}:60 "),
                         ("filter-gt", [BACH, 60.0]))

    def test_comma_field(self):
        field = "Ethnicities.White Alone, not Hispanic or Latino"
        self.assertEqual(hw4.parse_operation(f"percent:{field}"),
                         ("percent", [field]))

    def test_filter_state(self):
        self.assertEqual(hw4.parse_operation("filter-state:CA"),
                         ("filter-state", ["CA"]))

    def test_missing_state(self):
        self.assertRaises(hw4.OperationError, hw4.parse_operation,
                          "filter-state:")

    def test_unknown(self):
        self.assertRaises(hw4.OperationError, hw4.parse_operation,
                          "filter-eq:CA")

    def test_wrong_arg_count(self):
        self.assertRaises(hw4.OperationError, hw4.parse_operation,
                          f"filter-gt:{BACH}")

    def test_bad_number(self):
        self.assertRaises(hw4.OperationError, hw4.parse_operation,
                          f"filter-lt:{BACH}:sixty")

    def test_bad_field(self):
        self.assertRaises(hw4.OperationError, hw4.parse_operation,
                          "population:Education.PhD")


class TestSplitField(unittest.TestCase):
    def test_education(self):
        self.assertEqual(hw4.split_field(HS),
                         ("Education", "High School or Higher"))

    def test_income(self):
        self.assertEqual(hw4.split_field(POV),
                         ("Income", "Persons Below Poverty Level"))


class TestFilters(unittest.TestCase):
    def test_gt_strict(self):
        # A is exactly 50, so it must not be kept.
        self.assertEqual(hw4.filter_greater_than(COUNTIES, BACH, 50.0), [C])

    def test_gt_ethnicity(self):
        self.assertEqual(hw4.filter_greater_than(COUNTIES, HISP, 30.0),
                         [A, B])

    def test_lt_strict(self):
        self.assertEqual(hw4.filter_less_than(COUNTIES, HS, 90.0), [B])

    def test_lt_poverty(self):
        self.assertEqual(hw4.filter_less_than(COUNTIES, POV, 10.0), [C])

    def test_chained(self):
        first = hw4.filter_greater_than(COUNTIES, HISP, 30.0)
        self.assertEqual(hw4.filter_less_than(first, BACH, 30.0), [B])

    def test_original_unchanged(self):
        hw4.filter_greater_than(COUNTIES, BACH, 99.0)
        self.assertEqual(COUNTIES, [A, B, C])


class TestFieldPopulation(unittest.TestCase):
    def test_education(self):
        # 1000*0.5 + 3000*0.2 + 0 = 1100
        self.assertAlmostEqual(hw4.field_population(COUNTIES, BACH), 1100.0)

    def test_poverty(self):
        # 1000*0.1 + 3000*0.3 = 1000
        self.assertAlmostEqual(hw4.field_population(COUNTIES, POV), 1000.0)

    def test_empty(self):
        self.assertAlmostEqual(hw4.field_population([], HISP), 0.0)


class TestFieldPercent(unittest.TestCase):
    def test_weighted(self):
        # 1000 / 4000 = 25%, not the average of 10, 30, 5
        self.assertAlmostEqual(hw4.field_percent(COUNTIES, POV), 25.0)

    def test_single(self):
        self.assertAlmostEqual(hw4.field_percent([A], HISP), 40.0)

    def test_zero_population(self):
        self.assertRaises(ZeroDivisionError, hw4.field_percent, [C], POV)

    def test_empty(self):
        self.assertRaises(ZeroDivisionError, hw4.field_percent, [], POV)


class TestExecuteOperation(unittest.TestCase):
    def test_filter_state(self):
        self.assertEqual(hw4.execute_operation("filter-state", ["OR"],
                                               COUNTIES), [C])

    def test_filter_state_no_match(self):
        self.assertEqual(hw4.execute_operation("filter-state", ["ZZ"],
                                               COUNTIES), [])

    def test_non_filter_keeps_list(self):
        self.assertEqual(hw4.execute_operation("population-total", [],
                                               COUNTIES), COUNTIES)


class TestFormatCounty(unittest.TestCase):
    def test_has_name_state(self):
        self.assertTrue(hw4.format_county(A).startswith("A County, CA"))

    def test_has_demographics(self):
        self.assertIn("Hispanic or Latino", hw4.format_county(B))


if __name__ == "__main__":
    unittest.main()