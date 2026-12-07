"""Project 4: command-line operations processor for county demographics.

Usage:
    python hw4.py <operations-file>
"""

import sys
import build_data
import hw3
from data import CountyDemographics


SUPPORTED_FIELDS: list[str] = [
    "Education.Bachelor's Degree or Higher",
    "Education.High School or Higher",
    "Ethnicities.American Indian and Alaska Native Alone",
    "Ethnicities.Asian Alone",
    "Ethnicities.Black Alone",
    "Ethnicities.Hispanic or Latino",
    "Ethnicities.Native Hawaiian and Other Pacific Islander Alone",
    "Ethnicities.Two or More Races",
    "Ethnicities.White Alone",
    "Ethnicities.White Alone, not Hispanic or Latino",
    "Income.Persons Below Poverty Level",
]

# operation name -> number of arguments after the name
OPERATION_ARG_COUNTS: dict[str, int] = {
    "display": 0,
    "population-total": 0,
    "filter-state": 1,
    "filter-gt": 2,
    "filter-lt": 2,
    "population": 1,
    "percent": 1,
}


class OperationError(Exception):
    """Raised when an operations-file line is malformed."""


# ---------------------------------------------------------------------------
# Parsing
# ---------------------------------------------------------------------------

# Purpose: check that a field name is one of the supported fields.
# Input: field name. Output: the same field name, or raises OperationError.
def validate_field(field: str) -> str:
    if field not in SUPPORTED_FIELDS:
        raise OperationError(f"unsupported field '{field}'")
    return field


# Purpose: convert a numeric argument to a float.
# Input: argument text. Output: the float value, or raises OperationError.
def parse_number(text: str) -> float:
    try:
        return float(text)
    except ValueError:
        raise OperationError(f"invalid number '{text}'")


# Purpose: parse one nonblank operations line into an operation name and
#   its arguments (strings for fields/states, floats for thresholds).
# Input: a line of text. Output: (name, args), or raises OperationError.
def parse_operation(line: str) -> tuple[str, list]:
    parts = [part.strip() for part in line.strip().split(":")]
    name = parts[0]
    args = parts[1:]
    if name not in OPERATION_ARG_COUNTS:
        raise OperationError(f"unknown operation '{name}'")
    expected = OPERATION_ARG_COUNTS[name]
    if len(args) != expected:
        raise OperationError(
            f"'{name}' expects {expected} argument(s), got {len(args)}")
    if name == "filter-state":
        if args[0] == "":
            raise OperationError("missing state abbreviation")
        return (name, [args[0]])
    if name in ("filter-gt", "filter-lt"):
        return (name, [validate_field(args[0]), parse_number(args[1])])
    if name in ("population", "percent"):
        return (name, [validate_field(args[0])])
    return (name, [])


# ---------------------------------------------------------------------------
# Computation (wrappers around Project 3 functions)
# ---------------------------------------------------------------------------

# Purpose: split a field like "Education.High School or Higher" into its
#   category and key.
# Input: supported field name. Output: (category, key).
def split_field(field: str) -> tuple[str, str]:
    category, key = field.split(".", 1)
    return (category, key)


# Purpose: keep counties whose field value is strictly greater than threshold.
# Input: counties, supported field, threshold. Output: new list of counties.
def filter_greater_than(counties: list[CountyDemographics], field: str,
                        threshold: float) -> list[CountyDemographics]:
    category, key = split_field(field)
    if category == "Education":
        return hw3.education_greater_than(counties, key, threshold)
    if category == "Ethnicities":
        return hw3.ethnicity_greater_than(counties, key, threshold)
    return hw3.below_poverty_level_greater_than(counties, threshold)


# Purpose: keep counties whose field value is strictly less than threshold.
# Input: counties, supported field, threshold. Output: new list of counties.
def filter_less_than(counties: list[CountyDemographics], field: str,
                     threshold: float) -> list[CountyDemographics]:
    category, key = split_field(field)
    if category == "Education":
        return hw3.education_less_than(counties, key, threshold)
    if category == "Ethnicities":
        return hw3.ethnicity_less_than(counties, key, threshold)
    return hw3.below_poverty_level_less_than(counties, threshold)


# Purpose: estimate the 2014 subpopulation for a field.
# Input: counties, supported field. Output: estimated population (float).
def field_population(counties: list[CountyDemographics], field: str) -> float:
    category, key = split_field(field)
    if category == "Education":
        return hw3.population_by_education(counties, key)
    if category == "Ethnicities":
        return hw3.population_by_ethnicity(counties, key)
    return hw3.population_below_poverty_level(counties)


# Purpose: population-weighted percentage of a field across counties.
# Input: counties, supported field. Output: percentage, or raises
#   ZeroDivisionError when the total population is zero.
def field_percent(counties: list[CountyDemographics], field: str) -> float:
    total = hw3.population_total(counties)
    if total == 0:
        raise ZeroDivisionError("total population is zero")
    return 100 * field_population(counties, field) / total


# ---------------------------------------------------------------------------
# Output
# ---------------------------------------------------------------------------

# Purpose: build a readable multi-line description of one county.
# Input: a county. Output: string.
def format_county(county: CountyDemographics) -> str:
    lines = [f"{county.county}, {county.state}",
             f"\tPopulation: {county.population}",
             f"\tAge: {county.age}",
             f"\tEducation: {county.education}",
             f"\tEthnicity Percentages: {county.ethnicities}",
             f"\tIncome: {county.income}"]
    return "\n".join(lines)


# Purpose: run one parsed operation, printing its result.
# Input: name, args, current counties. Output: the new current list
#   (unchanged unless the operation is a filter).
def execute_operation(name: str, args: list,
                      counties: list[CountyDemographics]
                      ) -> list[CountyDemographics]:
    if name == "display":
        for county in counties:
            print(format_county(county))
        return counties
    if name == "filter-state":
        result = hw3.filter_by_state(counties, args[0])
        print(f"Filter: state == {args[0]} ({len(result)} entries)")
        return result
    if name == "filter-gt":
        result = filter_greater_than(counties, args[0], args[1])
        print(f"Filter: {args[0]} gt {args[1]} ({len(result)} entries)")
        return result
    if name == "filter-lt":
        result = filter_less_than(counties, args[0], args[1])
        print(f"Filter: {args[0]} lt {args[1]} ({len(result)} entries)")
        return result
    if name == "population-total":
        print(f"2014 population: {hw3.population_total(counties)}")
        return counties
    if name == "population":
        print(f"2014 {args[0]} population: "
              f"{field_population(counties, args[0])}")
        return counties
    # percent
    print(f"2014 {args[0]} percentage: {field_percent(counties, args[0])}")
    return counties


# Purpose: process every line of the operations file in order.
# Input: list of lines, starting counties. Output: None (prints results).
def process_lines(lines: list[str],
                  counties: list[CountyDemographics]) -> None:
    current = counties
    for line_number, line in enumerate(lines, start=1):
        if line.strip() == "":
            continue
        try:
            name, args = parse_operation(line)
            current = execute_operation(name, args, current)
        except OperationError as error:
            print(f"Error, line {line_number}: {error}. Skipping.")
        except ZeroDivisionError:
            print(f"Error, line {line_number}: cannot compute a percentage "
                  f"because the current population is zero.")


def main() -> None:
    if len(sys.argv) != 2:
        print("Usage: python hw4.py <operations-file>")
        sys.exit(1)
    try:
        with open(sys.argv[1]) as ops_file:
            lines = ops_file.readlines()
    except OSError as error:
        print(f"Error: could not open '{sys.argv[1]}': {error.strerror}")
        sys.exit(1)
    counties = build_data.get_data()
    print(f"{len(counties)} records loaded")
    process_lines(lines, list(counties))


if __name__ == "__main__":
    main()