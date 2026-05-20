# Part 2: Design an Evaluation Strategy for Text-to-SQL Agents

## Goal

A Text-to-SQL agent should be judged on more than whether it can generate SQL text.

## Recommended Evaluation Methods

### 1. SQL-level evaluation

Compare the generated SQL against a gold query.

Useful checks:

- Exact string match after normalization
- Clause-level comparison for `SELECT`, `FROM`, `JOIN`, `WHERE`, `GROUP BY`, `HAVING`, and `ORDER BY`
- Table and column usage comparison

This is useful for debugging, but exact match alone is too strict because there can be many valid SQL formulations.

### 2. Execution-based evaluation

Run the generated SQL against the database and compare the output to the expected result.

This is the most important evaluation method because it checks whether the query actually returns the right answer.

Measure:

- Whether the query executes without errors
- Whether the row set matches the expected result
- Whether counts, sums, averages, and other aggregates are correct
- Whether ordering is correct when it matters

### 3. Component-level evaluation

Score the query by parts:

- Correct tables
- Correct columns
- Correct joins
- Correct filters
- Correct aggregation
- Correct sorting

This helps diagnose where the agent fails, even if the final query is wrong.

### 4. Error recovery evaluation

Intentionally introduce failures and see how the agent responds.

Examples:

- Missing column names
- Wrong table references
- Invalid SQL syntax
- Ambiguous user requests

Measure whether the agent can recover by:

- Asking for clarification
- Correcting the SQL
- Retrying after a database error


## Practical Test Suite

A good benchmark should include a mix of query types:

- Simple single-table retrieval
- Projection and filtering
- Joins
- Self-joins
- Aggregation
- Grouping
- Ordering
- Top-k queries
- Ambiguous questions
- Error recovery cases


## How to Run the Evaluation

For each question:

1. Generate SQL.
2. Validate syntax.
3. Execute the query.
4. Compare the result to the expected output.
5. Record whether the query was correct, executable, and efficient.
6. If the agent returns a natural language answer, compare that answer to the actual result.

