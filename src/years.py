"""Does the 2023 advice hold in other years?

The labels below were committed, together with outputs/recommendations_2023.csv,
before any other year was analysed.
"""

HELD = "Held"
PARTLY = "Partly held"
NO_DIFFERENCE = "No clear difference"
REVERSED = "Reversed"
NOT_TESTABLE = "Not testable"


def split(options, joiner):
    return options.split(joiner) if options else []


def outcome(quietest_2023, advice_2023, advice, busier):
    """Label one counter in one year.

    quietest_2023  the option with the fewest passes in 2023
    advice_2023    recommended option(s) in 2023, e.g. "Saturday or Sunday"
    advice, busier the same rule applied to the other year
    """
    if not busier:
        return NO_DIFFERENCE
    if quietest_2023 in split(busier, " and "):
        return REVERSED
    if advice == advice_2023:
        return HELD
    return PARTLY
