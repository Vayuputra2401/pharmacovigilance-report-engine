"""
pader — a configuration-driven engine for generating traceable regulatory safety reports.

PADER is the first report type this system knows about, not the thing it is. Report structure,
section instructions and product metadata are data (`pader/config/`); the Python in this package
is the machinery that resolves analyses, scopes evidence, generates prose and verifies that every
number in that prose came from the data.
"""

__version__ = "2.0.0"
