# Prompt-to-SQL Query Guide

## �️ Interface Overview

When you run the application, you'll see a clean interface:

```
======================================================================
PROMPT TO SQL QUERY GENERATOR
======================================================================

Database Schema:
[Your database tables and columns]

======================================================================
See PROMPT.md for query examples and guidance
======================================================================

Enter your question (or 'quit' to exit):
>
```

**Clean & Minimal**: No verbose headers or debug info. Just the essentials!

---

## �📝 How to Write Effective Prompts

This guide helps you write natural language questions that will be converted to accurate PostgreSQL queries.

## ✅ Basic Query Examples

### Simple SELECT
```
Show all employees
```
```sql
SELECT * FROM employees;
```

### Filtering with WHERE
```
Find employees earning more than 70000
```
```sql
SELECT * FROM employees WHERE salary > 70000;
```

### Specific Date Range
```
List employees hired after 2020
```
```sql
SELECT * FROM employees WHERE hire_date > '2020-01-01';
```

---

## 📊 Aggregation Examples

### COUNT
```
Count total employees in the company
```
```sql
SELECT COUNT(*) FROM employees;
```

### GROUP BY
```
Count employees in each department
```
```sql
SELECT department, COUNT(*) FROM employees GROUP BY department;
```

### Average/SUM
```
Get average salary by department
```
```sql
SELECT department, AVG(salary) FROM employees GROUP BY department;
```

### MAX/MIN
```
Show the highest paid employee
```
```sql
SELECT * FROM employees ORDER BY salary DESC LIMIT 1;
```

---

## 🔗 Complex Query Examples

### Multiple Conditions
```
Show employees in engineering department with salary > 75000
```
```sql
SELECT * FROM employees 
WHERE department = 'engineering' AND salary > 75000;
```

### TOP-N Queries
```
Get top 5 highest paid employees
```
```sql
SELECT * FROM employees ORDER BY salary DESC LIMIT 5;
```

### Sorting
```
List all employees sorted by salary in descending order
```
```sql
SELECT * FROM employees ORDER BY salary DESC;
```

### Date Range Queries
```
Show employees hired in the last 5 years
```
```sql
SELECT * FROM employees 
WHERE hire_date >= CURRENT_DATE - INTERVAL '5 years';
```

### Year-based Queries
```
Count how many employees joined in each year
```
```sql
SELECT EXTRACT(YEAR FROM hire_date) as year, COUNT(*) 
FROM employees 
GROUP BY EXTRACT(YEAR FROM hire_date)
ORDER BY year;
```

---

## 💡 Best Practices

### DO:
✅ Be specific with column names and values
✅ Mention departments, salary ranges, dates clearly
✅ Use natural language - don't worry about SQL syntax
✅ Ask one question at a time
✅ Include filtering conditions when needed

### DON'T:
❌ Use SQL keywords in your prompt (let the AI handle syntax)
❌ Ask multiple questions in one prompt
❌ Be too vague (e.g., "show data" instead of "show employee data")
❌ Include explanation requests - queries are auto-explained by the system
❌ Ask for INSERT, UPDATE, or DELETE operations (read-only queries only)

---

## 🏢 Database Schema Reference

### employees table
- `id` - Employee ID (PRIMARY KEY)
- `name` - Employee name
- `department` - Department name
- `salary` - Employee salary
- `hire_date` - Date hired

### departments table
- `id` - Department ID (PRIMARY KEY)
- `name` - Department name
- `manager` - Manager name

---

## 📋 Query Types Supported

| Query Type | Example |
|-----------|---------|
| Simple SELECT | "Show all employees" |
| WHERE clause | "Find employees with salary > 50000" |
| GROUP BY | "Count employees by department" |
| ORDER BY/LIMIT | "Get top 3 highest paid employees" |
| DISTINCT | "Show all unique departments" |
| Date functions | "Find employees hired in 2021" |
| Date ranges | "Employees hired in last 2 years" |
| Aggregations | "Get average salary by department" |
| Multiple filters | "Engineering employees earning > 80000" |

---

## ⚠️ Limitations

- Only SELECT queries are allowed (read-only)
- Cannot modify database structure
- Cannot insert, update, or delete data
- Complex JOINs work best when phrased clearly
- Always review generated queries before execution

---

## 🆘 Troubleshooting

### Query fails with syntax error?
- Try rephrasing your question more specifically
- Make sure you're referring to correct column names
- Check the database schema above for available fields

### Date queries not working?
- For "last X years": "employees hired in the last 5 years"
- For specific years: "employees hired in 2021"
- For date ranges: "employees hired between 2020 and 2023"
- Avoid: "employees hired 5 years ago" (use "in the last 5 years" instead)

### No results returned?
- Verify your filtering conditions
- Try a simpler query first
- Check if the data exists in the database

### Unexpected results?
- Review the generated SQL query
- Make sure your question is clear
- Try being more specific with conditions

---

## 🚀 Quick Start Examples

Try these prompts to get started:

1. **"Show all employees"** - View complete employee list
2. **"Find employees earning more than 75000"** - Filter by salary
3. **"Count employees in each department"** - Group by department
4. **"Get top 5 highest paid employees"** - LIMIT with ORDER BY
5. **"Show employees hired after 2020"** - Date filtering
6. **"List all unique departments"** - DISTINCT departments
7. **"Average salary by department"** - Aggregation with GROUP BY
8. **"Find engineering employees with salary > 80000"** - Multiple filters

---

**Need help?** Check that your prompt is clear and specific!
