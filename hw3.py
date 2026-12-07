from data import CountyDemographics


def percentage(county: CountyDemographics, percent: float) -> float:
    return county.population['2014 Population'] * percent/100

#Task #1
def population_total(counties: list[CountyDemographics]) -> int:
    total = 0
    for county in counties:
        total += county.population['2014 Population']
    return int(total)

#Task #2
def filter_by_state(counties: list[CountyDemographics], state: str) -> list[CountyDemographics]:
    result = []
    for county in counties:
        if county.state == state:
            result.append(county)
    return result

#Task #3
def population_by_education(counties: list[CountyDemographics], key: str) -> float:
    total = 0.0
    for county in counties:
        if key in county.education:
            total += percentage(county, county.education[key])
    return total 

def population_by_ethnicity(counties: list[CountyDemographics], key: str) -> float:
    total = 0.0
    for county in counties:
        if key in county.ethnicities:
            total += percentage(county, county.ethnicities[key])
    return total

def population_below_poverty_level(counties: list[CountyDemographics]) -> float:
    total = 0.0
    for county in counties:
        if 'Persons Below Poverty Level' in county.income:
            total += percentage(county, county.income['Persons Below Poverty Level'])
    return total

#Task #4
def percent_by_education(counties: list[CountyDemographics], key: str) -> float:
    total = population_total(counties)
    if total == 0:
        return 0
    return 100 * population_by_education(counties, key) / total
 
def percent_by_ethnicity(counties: list[CountyDemographics], key: str) -> float:
    total = population_total(counties)
    if total == 0:
        return 0
    return 100 * population_by_ethnicity(counties, key) / total

def percent_below_poverty_level(counties: list[CountyDemographics]) -> float:
    total = population_total(counties)
    if total == 0:
        return 0
    return 100 * population_below_poverty_level(counties) / total

#Task #5
def education_greater_than(counties: list[CountyDemographics], key: str, threshold: float) -> list[CountyDemographics]:
    result = []
    for county in counties:
        if key in county.education:
            if county.education[key] > threshold:
                result.append(county)
    return result

def education_less_than(counties: list[CountyDemographics], key: str, threshold: float) -> list[CountyDemographics]:
    result = []
    for county in counties:
        if key in county.education:
            if county.education[key] < threshold:
                result.append(county)
    return result

def ethnicity_greater_than(counties: list[CountyDemographics], key: str, threshold: float) -> list[CountyDemographics]:
    result = []
    for county in counties:
        if key in county.ethnicities:
            if county.ethnicities[key] > threshold:
                result.append(county)
    return result

def ethnicity_less_than(counties: list[CountyDemographics], key: str, threshold: float) -> list[CountyDemographics]:
    result = []
    for county in counties:
        if key in county.ethnicities:
            if county.ethnicities[key] < threshold:
                result.append(county)
    return result

def below_poverty_level_greater_than(counties: list[CountyDemographics], threshold: float) -> list[CountyDemographics]:
    result = []
    for county in counties:
        if county.income['Persons Below Poverty Level'] > threshold:
            result.append(county)
    return result

def below_poverty_level_less_than(counties: list[CountyDemographics], threshold: float) -> list[CountyDemographics]:
    result = []
    for county in counties:
        if county.income['Persons Below Poverty Level'] < threshold:
            result.append(county)
    return result