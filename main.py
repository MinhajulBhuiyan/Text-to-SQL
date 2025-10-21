import os
import psycopg2
from dotenv import load_dotenv
import requests
import json
import sqlparse
import re

# Load environment variables
load_dotenv()

class PromptToSQLConverter:
    def __init__(self):
        """Initialize database connection and Gemini API"""
        self.db_config = {
            'host': os.getenv('DB_HOST', 'localhost'),
            'port': int(os.getenv('DB_PORT', 5432)),
            'user': os.getenv('DB_USER', 'postgres'),
            'password': os.getenv('DB_PASSWORD'),
            'dbname': os.getenv('DB_NAME')
        }

        try:
            conn = psycopg2.connect(**self.db_config)
            cursor = conn.cursor()
            cursor.execute("SELECT current_database();")
            dbname = cursor.fetchone()[0]
            cursor.close()
            conn.close()
        except Exception as e:
            print(f"❌ Database connection error: {e}")
        
        self.api_key = os.getenv('GEMINI_API_KEY')
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY not found in .env")
        
        self.model_name = self.get_available_model()
        self.api_url = f"https://generativelanguage.googleapis.com/v1/models/{self.model_name}:generateContent?key={self.api_key}"
        self.schema_info = self.get_database_schema()
    
    def get_available_model(self):
        """Get list of available models and return the best one for text generation"""
        list_url = f"https://generativelanguage.googleapis.com/v1/models?key={self.api_key}"
        
        try:
            response = requests.get(list_url, timeout=10)
            if response.status_code == 200:
                models_data = response.json()
                if 'models' in models_data:
                    # Look for models that support generateContent
                    preferred_models = [
                        'gemini-1.5-flash',
                        'gemini-1.5-pro', 
                        'gemini-1.5-flash-latest',
                        'gemini-pro',
                        'gemini-1.0-pro'
                    ]
                    
                    available_models = []
                    for model in models_data['models']:
                        model_name = model.get('name', '').replace('models/', '')
                        supported_methods = model.get('supportedGenerationMethods', [])
                        if 'generateContent' in supported_methods:
                            available_models.append(model_name)
                    
                    # Try to find preferred model
                    for preferred in preferred_models:
                        for available in available_models:
                            if preferred in available:
                                return available
                    
                    # If no preferred found, return first available
                    if available_models:
                        return available_models[0]
        except Exception as e:
            print(f"Warning: Could not fetch models list: {e}")
        
        # Default fallback
        return 'gemini-1.5-flash'
    
    def get_database_schema(self):
        """Retrieve database schema information from PostgreSQL"""
        try:
            conn = psycopg2.connect(**self.db_config)
            cursor = conn.cursor()
            schema = []
            # Get all tables in public schema
            cursor.execute("""
                SELECT table_name FROM information_schema.tables
                WHERE table_schema = 'public' AND table_type = 'BASE TABLE';
            """)
            tables = cursor.fetchall()
            for (table_name,) in tables:
                schema.append(f"\nTable: {table_name}")
                # Get columns for each table
                cursor.execute("""
                    SELECT column_name, data_type, is_nullable,
                           column_default,
                           (SELECT 'PRI' FROM information_schema.table_constraints tc
                            JOIN information_schema.key_column_usage kcu
                            ON tc.constraint_name = kcu.constraint_name
                            WHERE tc.table_name = %s AND kcu.column_name = c.column_name AND tc.constraint_type = 'PRIMARY KEY') AS key
                    FROM information_schema.columns c
                    WHERE table_name = %s AND table_schema = 'public';
                """, (table_name, table_name))
                columns = cursor.fetchall()
                for col in columns:
                    col_name, col_type, is_nullable, col_default, key = col
                    pk = ' PRIMARY KEY' if key == 'PRI' else ''
                    schema.append(f"  - {col_name} ({col_type}){pk}")
            cursor.close()
            conn.close()
            return "\n".join(schema)
        except psycopg2.Error as err:
            return f"Error getting schema: {err}"
    
    def generate_sql_query(self, prompt):
        """Convert natural language prompt to SQL query using Gemini API"""
        system_instruction = f"""
You are an expert PostgreSQL query generator. Convert natural language questions into valid PostgreSQL queries.

Database Schema:
{self.schema_info}

CRITICAL POSTGRESQL SYNTAX RULES:
1. Generate ONLY the SQL query text, absolutely nothing else
2. Use proper PostgreSQL syntax (NOT MySQL or other dialects)
3. Return only SELECT statements for safety (no INSERT, UPDATE, DELETE)
4. Use proper table and column names from the schema above
5. Do NOT use markdown formatting, code blocks, or any special characters
6. Do NOT add explanations, comments, or any text before or after the query
7. Do NOT include semicolon at the end
8. Return ONLY the raw SQL query

POSTGRE-SPECIFIC SYNTAX (IMPORTANT):
9. For string literals:
   - Always use single quotes: 'HR', 'Engineering', 'John Doe'
   - NEVER use double quotes for string values (double quotes are for identifiers)
   - Make sure all string literals are properly closed with matching quotes
   - Example: department = 'HR' (correct), department = "HR" (wrong)
10. For date/time operations:
   - Use INTERVAL syntax: CURRENT_DATE - INTERVAL '5 years'
   - Correct format: INTERVAL '5 years' (not '5 years ago')
   - Examples: INTERVAL '1 day', INTERVAL '6 months', INTERVAL '2 years'
   - Use CURRENT_DATE, CURRENT_TIMESTAMP for current date/time
   - For date comparisons: employees.hire_date >= CURRENT_DATE - INTERVAL 'X years'
   - NEVER do: CURRENT_DATE - employees.hire_date >= INTERVAL 'X years' (this is wrong!)
   - For date ranges: hire_date BETWEEN '2020-01-01' AND '2023-12-31'
   - For year extraction: EXTRACT(YEAR FROM hire_date)
11. For type casting:
   - Use :: syntax: column_name::integer or column_name::text
12. For string operations:
   - Use ILIKE for case-insensitive matching
   - Use || for string concatenation
13. For numeric operations:
   - Use :: to cast to numeric/decimal types

QUERY STRUCTURE RULES:
14. For complex queries:
    - Use JOINs for queries involving multiple tables
    - Use GROUP BY with aggregation functions (COUNT, SUM, AVG, MAX, MIN)
    - Use HAVING clause for filtering grouped results
    - Use subqueries with proper aliasing for complex logic
    - Use WITH clauses (CTEs) for clearer complex queries
    - Use window functions for ranking, running totals, etc.
    - Use ORDER BY with LIMIT for top-N queries
    - Use DISTINCT only when necessary
15. Always alias tables and use full qualified column names (table.column) in JOINs
16. Handle NULL values appropriately with COALESCE or IS NULL checks
17. Use CAST(value AS type) for explicit type conversion where needed
18. For date filtering:
    - "employees hired in the last X years": hire_date >= CURRENT_DATE - INTERVAL 'X years'
    - "employees hired after 2020": hire_date > '2020-01-01'
    - "employees hired in 2021": EXTRACT(YEAR FROM hire_date) = 2021
    - "employees hired between 2020 and 2023": hire_date BETWEEN '2020-01-01' AND '2023-12-31'

User Question: {prompt}

Generate only the SQL query:
"""
        payload = {
            "contents": [{
                "parts": [{
                    "text": system_instruction
                }]
            }],
            "generationConfig": {
                "temperature": 0,
                "maxOutputTokens": 2000,
                "topP": 0.95,
                "topK": 40,
            }
        }
        try:
            response = requests.post(
                self.api_url,
                headers={'Content-Type': 'application/json'},
                json=payload,
                timeout=30
            )
            if response.status_code != 200:
                return f"API Error {response.status_code}: {response.text}"
            result = response.json()
            # Extract the generated text
            if 'candidates' in result and len(result['candidates']) > 0:
                sql_query = result['candidates'][0]['content']['parts'][0]['text'].strip()
            else:
                return "Error: No response generated"
            # Clean up the query
            sql_query = sql_query.replace('```sql', '').replace('```', '').strip()
            sql_query = sql_query.strip('"\'')
            # Remove any text before SELECT
            if 'SELECT' in sql_query.upper():
                select_index = sql_query.upper().find('SELECT')
                sql_query = sql_query[select_index:]
            # Remove semicolon at the end
            sql_query = sql_query.rstrip(';').strip()
            return sql_query
        except requests.exceptions.RequestException as e:
            return f"Network error: {str(e)}"
        except Exception as e:
            return f"Error generating query: {str(e)}"
    
    def execute_query(self, sql_query):
        """Execute the generated SQL query in PostgreSQL with error handling"""
        try:
            conn = psycopg2.connect(**self.db_config)
            cursor = conn.cursor()
            
            # Validate query before execution
            validation_error = self.validate_query(sql_query)
            if validation_error:
                return None, f"Query validation warning: {validation_error}"
            
            # Execute the query
            cursor.execute(sql_query)
            results = cursor.fetchall()
            column_names = [desc[0] for desc in cursor.description]
            cursor.close()
            conn.close()
            return column_names, results
        except psycopg2.ProgrammingError as err:
            # Parse error message to give better feedback
            error_str = str(err)
            if "unterminated quoted string" in error_str:
                return None, f"PostgreSQL Syntax Error - Quote/String issue: {error_str}"
            elif "syntax error" in error_str.lower():
                return None, f"PostgreSQL Syntax Error: {error_str}"
            else:
                return None, f"SQL Programming Error: {error_str}"
        except psycopg2.OperationalError as err:
            return None, f"Database Operational Error: {err}"
        except psycopg2.Error as err:
            return None, f"Database Error: {err}"
        except Exception as err:
            return None, f"Unexpected Error: {err}"
    
    def validate_query(self, sql_query):
        """Validate the SQL query for potential issues"""
        query_upper = sql_query.upper().strip()
        
        # Check for dangerous operations
        dangerous_keywords = ['DROP', 'DELETE', 'TRUNCATE', 'ALTER TABLE', 'CREATE TABLE']
        for keyword in dangerous_keywords:
            if keyword in query_upper:
                return f"Dangerous operation detected: {keyword}. Only SELECT queries allowed."
        
        # Check for missing SELECT
        if not query_upper.startswith('SELECT'):
            return "Query must start with SELECT"
        
        # Check for unterminated string quotes
        single_quotes = sql_query.count("'")
        if single_quotes % 2 != 0:
            return "Unterminated string quote detected. Check for missing closing quotes."
        
        # Check for unterminated double quotes (though less common in SQL)
        double_quotes = sql_query.count('"')
        if double_quotes % 2 != 0:
            return "Unterminated double quote detected."
        
        return None
    
    def fix_postgresql_syntax(self, sql_query):
        """Fix common PostgreSQL syntax errors in generated queries"""
        fixed_query = sql_query

        # Fix INTERVAL syntax issues
        # Pattern: INTERVAL '5 years' - correct
        # Pattern: INTERVAL '5 years ago' - incorrect, remove 'ago'

        # Fix INTERVAL syntax with 'ago'
        fixed_query = re.sub(
            r"INTERVAL\s+'([^']+)\s+ago'",
            r"INTERVAL '\1'",
            fixed_query,
            flags=re.IGNORECASE
        )

        # Fix unterminated INTERVAL strings (missing closing quote)
        # Pattern: INTERVAL '5 years  -> INTERVAL '5 years'
        fixed_query = re.sub(
            r"INTERVAL\s+'([^']*)\s*$",
            lambda m: f"INTERVAL '{m.group(1)}'",
            fixed_query,
            flags=re.IGNORECASE
        )

        # Fix INTERVAL with missing closing quote before end of line
        # Pattern: INTERVAL '5 years WHERE -> INTERVAL '5 years' WHERE
        fixed_query = re.sub(
            r"INTERVAL\s+'([^']*)\s+(WHERE|AND|OR|ORDER|GROUP|HAVING|LIMIT)",
            lambda m: f"INTERVAL '{m.group(1)}' {m.group(2)}",
            fixed_query,
            flags=re.IGNORECASE
        )

        # Fix incomplete INTERVAL statements (unterminated quotes)
        # If INTERVAL doesn't have proper closing quote
        if "INTERVAL '" in fixed_query and fixed_query.count("INTERVAL '") > fixed_query.count("'", fixed_query.find("INTERVAL '")):
            # Try to find and fix incomplete intervals
            fixed_query = re.sub(
                r"INTERVAL\s+'([^']*)\s+(?:years|months|days|hours|minutes|seconds)(?!\s*')",
                r"INTERVAL '\1 \2'",
                fixed_query,
                flags=re.IGNORECASE
            )

        # Fix missing quotes in INTERVAL
        fixed_query = re.sub(
            r"INTERVAL\s+([0-9]+)\s+(year|month|day|hour|minute|second)s?(?!\s*')",
            r"INTERVAL '\1 \2s'",
            fixed_query,
            flags=re.IGNORECASE
        )

        # Fix CURRENT_DATE - INTERVAL syntax
        fixed_query = re.sub(
            r"CURRENT_DATE\s*-\s*INTERVAL\s+'([^']+)'",
            lambda m: f"CURRENT_DATE - INTERVAL '{m.group(1)}'",
            fixed_query
        )
        
        # Fix the common error: CURRENT_DATE - hire_date >= INTERVAL 'X years'
        # This should be: hire_date >= CURRENT_DATE - INTERVAL 'X years'
        fixed_query = re.sub(
            r"CURRENT_DATE\s*-\s*(\w+\.hire_date)\s*>=\s*INTERVAL\s+'([^']+)'",
            r"\1 >= CURRENT_DATE - INTERVAL '\2'",
            fixed_query
        )
        
        # Fix similar pattern with other date columns
        fixed_query = re.sub(
            r"CURRENT_DATE\s*-\s*(\w+\.\w+)\s*>=\s*INTERVAL\s+'([^']+)'",
            r"\1 >= CURRENT_DATE - INTERVAL '\2'",
            fixed_query
        )
        
        # Fix unterminated string quotes - more comprehensive approach
        # Find all quoted strings and ensure they're properly closed
        
        # First, let's find all quoted strings in the query
        quote_positions = []
        in_string = False
        for i, char in enumerate(fixed_query):
            if char == "'":
                if not in_string:
                    in_string = True
                    quote_positions.append(i)
                else:
                    in_string = False
                    quote_positions.append(i)
        
        # If we have an odd number of quotes, the last string is unterminated
        if len(quote_positions) % 2 == 1:
            # Find the last quote position and add closing quote after it
            last_quote_pos = quote_positions[-1]
            # Insert closing quote after the last quote
            fixed_query = fixed_query[:last_quote_pos+1] + "'" + fixed_query[last_quote_pos+1:]
        
        # Remove any extra consecutive quotes that might have been added incorrectly
        # Pattern: ''+ -> ' (replace multiple consecutive quotes with single)
        while "''" in fixed_query:
            fixed_query = fixed_query.replace("''", "'")
        
        return fixed_query
    
    def format_results(self, column_names, results):
        """Format query results for display, handling large datasets and complex types"""
        if not results:
            return "No results found."
        
        # Limit display to first 100 rows to avoid overwhelming output
        display_results = results[:100]
        
        # Calculate column widths with reasonable limits
        max_col_width = 30
        widths = []
        
        for i, name in enumerate(column_names):
            width = min(len(str(name)), max_col_width)
            for row in display_results:
                if i < len(row):
                    val_width = min(len(str(row[i])), max_col_width)
                    width = max(width, val_width)
            widths.append(width)
        
        # Create header
        header = " | ".join(name[:widths[i]].ljust(widths[i]) for i, name in enumerate(column_names))
        separator = "-+-".join("-" * width for width in widths)
        
        # Create rows with truncation for long values
        rows = []
        for row in display_results:
            formatted_row = []
            for i, val in enumerate(row):
                str_val = str(val)
                if len(str_val) > widths[i]:
                    str_val = str_val[:widths[i]-3] + "..."
                formatted_row.append(str_val.ljust(widths[i]))
            rows.append(" | ".join(formatted_row))
        
        output = f"\n{header}\n{separator}\n" + "\n".join(rows)
        
        # Add note if results were truncated
        if len(results) > 100:
            output += f"\n\n... (showing 100 of {len(results)} rows)"
        
        return output


def main():
    """Main function to run the prompt-to-SQL converter"""
    print("=" * 70)
    print("PROMPT TO SQL QUERY GENERATOR")
    print("=" * 70)
    
    try:
        converter = PromptToSQLConverter()
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("Check: GEMINI_API_KEY and database credentials in .env")
        return
    
    print("\nDatabase Schema:")
    print(converter.schema_info)
    print("\n" + "=" * 70)
    print("See PROMPT.md for query examples and guidance")
    print("=" * 70)
    
    while True:
        print("\nEnter your question (or 'quit' to exit):")
        prompt = input("> ").strip()
        
        if prompt.lower() in ['quit', 'exit', 'q']:
            print("Goodbye!")
            break
        
        if not prompt:
            continue
        
        # Generate SQL query
        print("\n[Generating SQL query...]")
        sql_query = converter.generate_sql_query(prompt)
        
        if sql_query.startswith("Error") or sql_query.startswith("API Error") or sql_query.startswith("Network error"):
            print(f"\n❌ {sql_query}")
            continue
        
        print("\nGenerated SQL Query:")
        print("-" * 70)
        try:
            formatted_sql = sqlparse.format(sql_query, reindent=True, keyword_case='upper')
            print(formatted_sql)
        except:
            print(sql_query)
        print("-" * 70)
        
        # Ask if user wants to execute
        execute = input("\nExecute this query? (y/n): ").strip().lower()
        
        if execute != 'y':
            print("Query skipped.")
            continue
        
        # Fix PostgreSQL syntax before execution
        fixed_sql_query = converter.fix_postgresql_syntax(sql_query)
        
        if fixed_sql_query != sql_query:
            print("\n[Syntax correction applied]")
            print("Original:", sql_query)
            print("Fixed:   ", fixed_sql_query)
        
        if fixed_sql_query != sql_query:
            print("\n[Syntax correction applied]")
            print("Corrected Query:")
            print("-" * 70)
            try:
                formatted_sql = sqlparse.format(fixed_sql_query, reindent=True, keyword_case='upper')
                print(formatted_sql)
            except:
                print(fixed_sql_query)
            print("-" * 70)
        
        # Execute the query
        print("\n[Executing query...]")
        column_names, results = converter.execute_query(fixed_sql_query)
        
        if column_names:
            print("\n✅ Query executed successfully!")
            print("\nQuery Results:")
            print(converter.format_results(column_names, results))
            print(f"\nTotal rows returned: {len(results)}")
        else:
            print(f"\n❌ {results}")  # Error message
            print("\nThis might be a complex query that needs refinement.")
            print("Try rephrasing your question more specifically.")
        
        print("\n" + "=" * 70)


if __name__ == "__main__":
    main()