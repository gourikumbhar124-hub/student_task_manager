from flask import Flask, request, redirect, render_template, session

from db_config import get_database_connection

#Create flask application
app = Flask(__name__)

app.secret_key = 'student_task_manager'



#----------------
# LOGIN PAGE
#----------------

@app.route('/login', methods=['GET', 'POST'])
def login():

 if request.method == 'POST':
 
     username = request.form['username']
     password = request.form['password']
 
     # Create database connection
     connection = get_database_connection()
 
     # Create cursor object
     cursor = connection.cursor(dictionary=True)
 
     query = """
         SELECT * FROM users
         WHERE username = %s AND password = %s
     """
 
     cursor.execute(query, (username, password))
 
     user = cursor.fetchone()
 
     cursor.close()
 
     connection.close()
 
     # Check if user is authenticated
     if user:
 
         session['user_id'] = user['user_id']
         session['full_name'] = user['full_name']
 
         # if user present in session redirect to the dashboard
         return redirect('/')
 
     else:
 
         return render_template(
             'login.html',
             error='Invalid Username or Password'
         )
 
 return render_template(
     'login.html',
     error=None
 )

#DASHBOARD(HOME PAGE)
@app.route('/')
def home():

    #Check user login
    if 'user_id' not in session:
        return redirect('/login')
    
    connection = get_database_connection()

    cursor = connection.cursor()

    #------------------------
    #Total Students
    #------------------------

    cursor.execute(

        "SELECT COUNT(*) FROM students"

    )

    total_students = cursor.fetchone()[0]

    #TOTAL TASKS

    cursor.execute(
    
        "SELECT COUNT(*) FROM tasks"
    
    )
    total_tasks = cursor.fetchone()[0]

    #TOTAL ATTENDANCE
    cursor.execute(
        
        "SELECT COUNT(*) FROM attendance"
        
    )
    total_attendance= cursor.fetchone()[0]

    #TOTAL ASSIGNMENT
    cursor.execute(
        
        "SELECT COUNT(*) FROM student_tasks"
        
    )
    total_assignments = cursor.fetchone()[0]
    
    cursor.close()

    connection.close()

    return render_template(
        'index.html',
        total_students=total_students,
        total_tasks=total_tasks,
        total_attendance=total_attendance,
        total_assignments=total_assignments
    )


# Add Students Page
@app.route('/add_student/',methods=['GET','POST'])
def add_student():

    #Check user login
    if 'user_id' not in session:
        return redirect('/login')
    
    if request.method == 'POST':

        first_name = request.form['first_name']
        last_name = request.form['last_name']
        gender = request.form['gender']
        mobile_number = request.form['mobile_number']
        email = request.form['email']
        course_name = request.form['course_name']

        connection = get_database_connection()

        cursor = connection.cursor()

        query = """
            INSERT INTO students (
                first_name,
                last_name,
                gender,
                mobile_number,
                email,
                course_name,
                admission_date
            )
            VALUES (%s, %s, %s, %s, %s, %s, CURDATE())
        """

        cursor.execute(
            query,
            (
                first_name,
                last_name,
                gender,
                mobile_number,
                email,
                course_name,
            )
        )

        connection.commit()

        cursor.close()

        connection.close()

        return redirect('/students')

    return render_template(
            'add_student.html'
        )


#Students Page
@app.route('/students')
def students():
    #Check user login
    if 'user_id' not in session:
        return redirect('/login')
    
    connection = get_database_connection()

    cursor = connection.cursor(dictionary=True)

    query = "SELECT * FROM students"

    cursor.execute(query)

    student_list = cursor.fetchall()

    for index, student in enumerate(student_list, start=1):
        student['display_id'] = index

    cursor.close()

    connection.close()

    return render_template(
        'students.html',
        students = student_list
    )


@app.route('/edit_student/<int:student_id>',methods=['GET', 'POST'])
def edit_student(student_id):

    #Check user login
    if 'user_id' not in session:
        return redirect('/login')
    
    #create database connection
    connection = get_database_connection()

    #create cursor object
    cursor = connection.cursor(dictionary=True)

    #check form submission
    if request.method == 'POST':

        first_name = request.form['first_name']
        last_name = request.form['last_name']
        gender = request.form['gender']
        mobile_number = request.form['mobile_number']
        email = request.form['email']
        course_name = request.form['course_name']

        #SQL Update Query
        query = """
            UPDATE students
            SET

                first_name = %s,
                last_name = %s,
                gender = %s,
                mobile_number = %s,
                email = %s,
                course_name = %s
            WHERE student_id = %s
        """
        #Execute query
        cursor.execute(
            query,(
                first_name,
                last_name,
                gender,
                mobile_number,
                email,
                course_name,
                student_id
            )
        )

        #save changes
        connection.commit()

        #Close connection
        cursor.close()

        connection.close()

        #Redirect to students list

        return redirect('/students')

    #Fetch existing student data
    query="""
        SELECT * FROM students WHERE student_id = %s
    """

    #Execute query
    cursor.execute(query, (student_id,))

    #Fetch single student
    student = cursor.fetchone()

    #Close database connection
    cursor.close()

    connection.close()

    return render_template(
            'edit_student.html',
            student=student
    )

#Delete student
@app.route('/delete_student/<int:student_id>')
def delete_student(student_id):
            #Check user login
            if 'user_id' not in session:
                return redirect('/login')

            #Create database connection
            connection = get_database_connection()

            #create Cursor Object
            cursor = connection.cursor()

            #SQL Delete query
            query="""
                DELETE FROM students 
                WHERE student_id = %s
            
            """
            #Execute query
            cursor.execute(query,(student_id,))


            #Save changes
            connection.commit()

            #Close database
            cursor.close()

            connection.close()

            #redirect to student list page
            return redirect('/students')

#Attendance page
@app.route('/attendance', methods=['GET','POST'])
def attendance():
    #Check user login
    if 'user_id' not in session:
        return redirect('/login')
    
     #Create database connection
    connection = get_database_connection()

    #Create cursor object
    cursor = connection.cursor(dictionary=True)

    #Store attendance details in the table 
    if request.method == 'POST':

         #Get form data
         student_id = request.form['student_id']
         attendance_date = request.form['attendance_date']
         attendance_status = request.form['attendance_status']
         remarks = request.form['remarks']

         #SQL Insert query to add attendance details

         query = """
            INSERT INTO attendance 
            (
                student_id,
                attendance_date,
                attendance_status,
                remarks
            )
            VALUES
            (%s, %s, %s, %s)


        """

         #Execute query
         cursor.execute(
              query,
              (
                   student_id,
                   attendance_date,
                   attendance_status,
                   remarks

              )
         )
         #Save changes
         connection.commit()

         return redirect('/attendance_report')

    #Fetch all students names in the select student
    query = """
        SELECT * FROM students
        ORDER BY first_name ASC
    """ 
    #Execute query 
    cursor.execute(query)

    #Fetch student 
    student_list = cursor.fetchall()

    #Close connection
    cursor.close()

    connection.close()

    #Load PAge
    return render_template(
         'attendance.html',
         students = student_list
    )


#Attendance Report
@app.route('/attendance_report')
def attendance_report():

    #Check user login
    if 'user_id' not in session:
        return redirect('/login')
    
     #Create database connection 
    connection = get_database_connection()

     #create cursor object

    cursor = connection.cursor(dictionary=True)

     #SQL query with INNER JOIN 

    query = """
        SELECT

            attendance.attendance_id,
            attendance.attendance_date,
            attendance.attendance_status,
            attendance.remarks,

            students.first_name,
            students.last_name,
            students.course_name
            FROM attendance

            INNER JOIN students
                ON attendance.student_id = students.student_id

            ORDER BY attendance.attendance_id DESC

    """
        #Execute query
    cursor.execute(query)

        #Fetch records
    attendance_list = cursor.fetchall()

    for index, attendance in enumerate(attendance_list, start=1):
        attendance['display_id'] = index

    cursor.close()

    connection.close()

    return render_template(
            'attendance_report.html',
            attendance_records=attendance_list  
        )

#Add task page
@app.route('/add_task', methods=['GET', 'POST'])
def add_task():
    #Check user login
    if 'user_id' not in session:
        return redirect('/login')
    
     #Save Task
    if request.method == 'POST':

        #Get Form data
        task_name = request.form['task_name']
        task_description = request.form['task_description']
        due_date = request.form['due_date']
        maximum_marks = request.form['maximum_marks']

        connection = get_database_connection()

        cursor = connection.cursor()

        #SQL INSERT query
        query = """
            INSERT INTO tasks
            (
                task_name,
                task_description,
                due_date,
                maximum_marks
            )
            VALUES
            (%s, %s, %s, %s)

        """

        #execute Query
        cursor.execute(

            query,
            (
                task_name,
                task_description,
                due_date,
                maximum_marks
            )
        )




        connection.commit()

        cursor.close()

        connection.close()

        return redirect('/tasks')
     
    return render_template('/add_task.html')



#Tasks Page
@app.route('/tasks')
def tasks():
    #Check user login
    if 'user_id' not in session:
        return redirect('/login')
    
    #create database connection
    connection = get_database_connection()

    #create cursor object
    cursor = connection.cursor(dictionary=True)

    #SQL query 
    query = """
        SELECT * FROM tasks
        ORDER BY task_id DESC

    """

    #execute query
    cursor.execute(query)

    #Fetch tasks
    task_list = cursor.fetchall()

    for index, task in enumerate(task_list, start=1):
        task['display_id'] = index

    #close connection
    cursor.close()

    connection.close()

    #Load TAsk List page
    return render_template(

        'tasks.html',
        tasks=task_list
    )
# Assign TAsk to the student 
@app.route('/assign_task', methods=["GET","POST"])
def assign_task():

    #Check user login
    if 'user_id' not in session:
        return redirect('/login')
    
    #Create database connection

    connection = get_database_connection()

    cursor = connection.cursor(dictionary=True)

    #Save assignment 
    if request.method == "POST":

        #Get form data 
        student_id = request.form['student_id']
        task_id = request.form['task_id']
        submission_status = request.form['submission_status']
        marks_obtained = request.form['marks_obtained']
        remarks = request.form['remarks']

        #SQL INSERT query
        query = """
            INSERT INTO student_tasks
            (
                student_id,
                task_id,
                submission_status,
                marks_obtained,
                remarks,
                submission_date
            )
            VALUES
            (%s, %s, %s, %s, %s, CURDATE())

        """

        cursor.execute(
             query,
             (
                student_id,
                task_id,
                submission_status,
                marks_obtained,
                remarks
             )
        )

        connection.commit()

        return redirect('/student_tasks')

    #Fetch students
    cursor.execute("""
        SELECT * FROM students
        ORDER BY first_name ASC
    """)
    student_list = cursor.fetchall()

    #Fetch tasks
    cursor.execute("""
        SELECT * FROM tasks
        ORDER BY task_name ASC
    """)

    task_list = cursor.fetchall()

    #close connection
    cursor.close()

    connection.close()

    return render_template(
        'assign_task.html',
        students=student_list,
        tasks=task_list
    )
#Student Task report
@app.route('/student_tasks')
def student_tasks():

    #Check user login
    if 'user_id' not in session:
        return redirect('/login')

    connection = get_database_connection()

    cursor = connection.cursor(dictionary=True)

     #SQL Query with multiple joins
    query = """
        SELECT 
            student_tasks.student_task_id,
            student_tasks.submission_status,
            student_tasks.marks_obtained,
            student_tasks.submission_date,
            student_tasks.remarks,

            students.first_name,
            students.last_name,

            tasks.task_name,
            tasks.maximum_marks

        FROM student_tasks

        INNER JOIN students
            ON student_tasks.student_id = students.student_id
        
        INNER JOIN tasks 
            ON student_tasks.task_id = tasks.task_id

        ORDER BY student_tasks.student_task_id DESC

    """

    cursor.execute(query)

    task_records = cursor.fetchall()

    for index, record in enumerate(task_records, start=1):
        record['display_id'] = index

    cursor.close()

    connection.close()

    return render_template(
        'student_tasks.html',
        task_records=task_records
    )


#Attendance Summary REport
@app.route('/attendance_summary')
def attendance_summary():

    #Check user login
    if 'user_id' not in session:
        return redirect('/login')
    
     #Create database connection
    connection = get_database_connection()

    cursor = connection.cursor(dictionary=True)

    #SQL summary query
    query = """
        SELECT
            attendance_date,

            COUNT(attendance_id) AS total_records,

            SUM(
                CASE 
                    WHEN attendance_status = 'Present'
                    THEN 1
                    ELSE 0
                END

            ) AS total_present,
            SUM(
                CASE 
                    WHEN attendance_status = 'Absent'
                    THEN 1
                    ELSE 0
                    END
            
            ) AS total_absent,
            SUM(
                CASE 
                    WHEN attendance_status = 'Leave'
                    THEN 1
                    ELSE 0
                    END
            
            ) AS total_leave

        FROM attendance

        GROUP BY attendance_date

        ORDER BY attendance_date DESC

    """
    cursor.execute(query)
    
    attendance_summary_records = cursor.fetchall()

    cursor.close()

    connection.close()

    return render_template(
          'attendance_summary.html',
          attendance_summary_records = attendance_summary_records
     )

#Student Performance report 

# Student Performance Report
@app.route('/performance_report')
def performance_report():
    #Check user login
    if 'user_id' not in session:
        return redirect('/login')
    
    # Create database connection
    connection = get_database_connection()

    # Create cursor object
    cursor = connection.cursor(dictionary=True)

    # SQL query
    query = """
        SELECT

            students.student_id,
            students.first_name,
            students.last_name,
            students.course_name,

            COUNT(student_tasks.student_task_id) AS total_tasks,

            SUM(student_tasks.marks_obtained) AS total_marks,

            AVG(student_tasks.marks_obtained) AS average_marks,

            SUM(
                CASE
                    WHEN student_tasks.submission_status = 'Submitted'
                    THEN 1
                    ELSE 0
                END
            ) AS submitted_tasks

        FROM students

        LEFT JOIN student_tasks
            ON students.student_id = student_tasks.student_id

        GROUP BY
            students.student_id,
            students.first_name,
            students.last_name,
            students.course_name

        ORDER BY total_marks DESC
    """

    # Execute query
    cursor.execute(query)

    # Fetch report data
    performance_records = cursor.fetchall()

    for index, record in enumerate(performance_records, start=1):
        record['display_id'] = index

    # Close connection
    cursor.close()
    connection.close()

    return render_template(
        'performance_report.html',
        performance_records=performance_records
    )

#Logout
@app.route('/logout')
def logout():

    session.clear()

    return redirect('/login')

if __name__ == '__main__':
     app.run(debug=True)
