CREATE TABLE employees (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100),
    department VARCHAR(50),
    salary DECIMAL(10, 2),
    hire_date DATE
);

CREATE TABLE departments (
    id SERIAL PRIMARY KEY,
    name VARCHAR(50),
    manager VARCHAR(100)
);

-- Insert sample data

INSERT INTO employees (name, department, salary, hire_date) VALUES
('Abdul Karim', 'Engineering', 72000.00, '2020-02-10'),
('Shamima Akter', 'Marketing', 68000.00, '2019-04-15'),
('Md. Hasan', 'Engineering', 81000.00, '2018-07-12'),
('Farzana Islam', 'HR', 61000.00, '2021-03-05'),
('Rashidul Islam', 'Finance', 70000.00, '2022-01-20'),
('Nasrin Sultana', 'Engineering', 75000.00, '2020-05-18'),
('Jannatul Ferdous', 'Marketing', 67000.00, '2019-08-22'),
('Sajjad Hossain', 'Engineering', 82000.00, '2018-09-30'),
('Mizanur Rahman', 'HR', 62000.00, '2021-06-14'),
('Tania Rahman', 'Finance', 71000.00, '2022-03-11'),
('Mahmudul Hasan', 'Engineering', 73000.00, '2020-11-25'),
('Rokeya Begum', 'Marketing', 66000.00, '2019-12-19'),
('Imran Hossain', 'Engineering', 80000.00, '2018-10-05'),
('Shirin Akter', 'HR', 63000.00, '2021-08-23'),
('Jashim Uddin', 'Finance', 72000.00, '2022-05-17'),
('Sumaiya Islam', 'Engineering', 76000.00, '2020-07-29'),
('Rifat Hossain', 'Marketing', 69000.00, '2019-09-13'),
('Kawsar Ahmed', 'Engineering', 83000.00, '2018-11-21'),
('Nusrat Jahan', 'HR', 64000.00, '2021-10-02'),
('Shuvo Roy', 'Finance', 73000.00, '2022-07-08'),
('Mehedi Hasan', 'Engineering', 74000.00, '2020-03-16'),
('Fatema Khatun', 'Marketing', 70000.00, '2019-05-27'),
('Raihan Kabir', 'Engineering', 84000.00, '2018-12-15'),
('Mou Sultana', 'HR', 65000.00, '2021-12-30');


INSERT INTO departments (name, manager) VALUES
('Engineering', 'Abdul Karim'),
('Engineering', 'Nasrin Sultana'),
('Engineering', 'Md. Hasan'),
('Marketing', 'Shamima Akter'),
('Marketing', 'Jannatul Ferdous'),
('Marketing', 'Rokeya Begum'),
('HR', 'Farzana Islam'),
('HR', 'Mizanur Rahman'),
('HR', 'Shirin Akter'),
('Finance', 'Rashidul Islam'),
('Finance', 'Tania Rahman'),
('Finance', 'Jashim Uddin');