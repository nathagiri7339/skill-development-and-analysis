import pickle
from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
import os
from docx import Document
import fitz  # PyMuPDF

# Initialize Flask app
app = Flask(__name__)
app.secret_key = 'your_secret_key'  # Change this to a secure key
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///users.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = 'uploads/'

# Initialize SQLAlchemy
db = SQLAlchemy(app)

# Ensure the upload folder exists
if not os.path.exists(app.config['UPLOAD_FOLDER']):
    os.makedirs(app.config['UPLOAD_FOLDER'])


try:
    with open('programming_languages_ranking.pkl', 'rb') as f:
        df = pickle.load(f)
except FileNotFoundError:
    df = None
    print("Warning: Programming languages ranking file not found.")


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    previous_scores = db.Column(db.JSON, nullable=True) 
    recommendations = db.Column(db.JSON, nullable=True)  


# Predefined skills and MCQs
skills = {
        'Python': [
    ("What is the output of `print(id([]) == id([]))`?", "False", ["True", "False", "None", "Error"]),
    ("What is the result of `all([True, False, True])`?", "False", ["True", "False", "None", "Error"]),
    ("Which method is used to implement a singleton pattern in Python?", "__new__", ["__init__", "__new__", "__singleton__", "init"]),
    ("What does the `@staticmethod` decorator do?", "Defines a static method", ["Defines an instance method", "Defines a class method", "Defines a static method", "Defines a constructor"]),
    ("What is the output of `print(repr('Hello'))`?", "'Hello'", ["'Hello'", "Hello", "'Hello world'", "Error"]),
    ("Which of the following is a mutable data type?", "Dictionary", ["Tuple", "String", "Dictionary", "Int"]),
    ("What is the output of `print(type(lambda x: x))`?", "<class 'function'>", ["<class 'function'>", "<class 'lambda'>", "<class 'method'>", "Error"]),
    ("What will `print({1, 2, 3} | {3, 4})` display?", "{1, 2, 3, 4}", ["{1, 2, 3, 4}", "{3}", "{1, 2, 4}", "None"]),
    ("How can you copy an object without referencing the original?", "copy.deepcopy()", ["obj.copy()", "copy()", "copy.deepcopy()", "deepcopy(obj)"]),
    ("Which method is called when an object is created?", "__init__", ["__new__", "__init__", "__str__", "__del__"]),
    ],
    'Java': [
        ("What is the output of `System.out.println(10 + 20 + \"30\")`?", "3030", ["1030", "3030", "50", "Error"]),
    ("Which keyword is used to prevent inheritance of a class?", "final", ["final", "static", "abstract", "private"]),
    ("What does the 'volatile' keyword do in Java?", "Ensures visibility of changes across threads", ["Prevents inheritance", "Makes a variable immutable", "Ensures visibility of changes across threads", "None"]),
    ("What does 'super()' call in a subclass constructor?", "Parent class constructor", ["Child class constructor", "A random constructor", "Parent class constructor", "None"]),
    ("What will `System.out.println(5/0);` result in?", "ArithmeticException", ["0", "5", "ArithmeticException", "Error"]),
    ("Which of the following is a marker interface?", "Serializable", ["Cloneable", "Runnable", "Serializable", "Comparable"]),
    ("What is the output of `System.out.println('A' + 'B');`?", "131", ["AB", "65B", "131", "Error"]),
    ("Which Java collection is synchronized?", "Vector", ["ArrayList", "HashMap", "LinkedList", "Vector"]),
    ("What does the `final` keyword indicate when used with a method?", "It cannot be overridden", ["It is static", "It cannot be overridden", "It can be overridden", "None"]),
    ("What is the default value of a boolean in Java?", "false", ["true", "null", "0", "false"]),
    ],
'sql' : [
    ("Which SQL clause is used to filter records?", "WHERE", ["SELECT", "WHERE", "JOIN", "ORDER"]),
    ("What will `NULL = NULL` return?", "NULL", ["NULL", "TRUE", "FALSE", "Error"]),
    ("Which command is used to remove a table from a database?", "DROP", ["DELETE", "REMOVE", "DROP", "TRUNCATE"]),
    ("What does the `JOIN` clause do?", "Combines rows from two tables", ["Combines rows from two tables", "Adds new rows", "Deletes rows", "Selects rows"]),
    ("What function is used to count non-null values?", "COUNT", ["COUNT", "SUM", "MAX", "AVG"]),
    ("Which SQL clause is used to sort the result set?", "ORDER BY", ["WHERE", "ORDER BY", "GROUP BY", "HAVING"]),
    ("What does `GROUP BY` do?", "Groups rows that have the same values", ["Filters records", "Groups rows that have the same values", "Combines tables", "Sorts results"]),
    ("Which command is used to remove all records from a table?", "TRUNCATE", ["DELETE", "DROP", "TRUNCATE", "REMOVE"]),
    ("What is the default sorting order of `ORDER BY`?", "Ascending", ["Descending", "Random", "Ascending", "None"]),
    ("What is the function of `DISTINCT` in SQL?", "Removes duplicate rows", ["Adds rows", "Removes duplicate rows", "Filters rows", "Sorts rows"]),
    ],
'html': [
    ("What does `<meta charset='UTF-8'>` specify?", "Character encoding", ["Viewport settings", "Character encoding", "Page title", "CSS path"]),
    ("Which element represents emphasized text?", "<em>", ["<strong>", "<em>", "<italic>", "<mark>"]),
    ("What does `<!DOCTYPE html>` do?", "Defines the document type", ["Links CSS", "Defines the document type", "Comments HTML", "None"]),
    ("Which attribute specifies the URL of an image?", "src", ["href", "src", "link", "url"]),
    ("How is a comment added in HTML?", "<!-- comment -->", ["<!-- comment -->", "// comment", "<comment>", "{comment}"]),
    ("Which tag is used to create a hyperlink?", "<a>", ["<link>", "<href>", "<a>", "<url>"]),
    ("What does the `<table>` tag represent?", "A table structure", ["A division", "An image", "A table structure", "A list"]),
    ("Which attribute is used to add a background color to a page?", "bgcolor", ["background", "color", "bgcolor", "style"]),
    ("Which tag is used to create a line break?", "<br>", ["<hr>", "<br>", "<li>", "<break>"]),
    ("What is the purpose of the `<head>` element?", "Contains meta information", ["Contains content", "Contains meta information", "Contains links to external files", "Contains scripts"]),
    ],
'css' :[
    ("What is the default positioning in CSS?", "static", ["relative", "absolute", "static", "fixed"]),
    ("Which property changes text color?", "color", ["font-size", "text-color", "color", "text-style"]),
    ("What does `display: inline-block;` do?", "Displays block element inline", ["Centers elements", "Displays block element inline", "Hides elements", "Aligns elements"]),
    ("How to apply a style to a specific element id?", "#id", ["#id", ".class", "id()", "@id"]),
    ("What will `margin: 0 auto;` do?", "Centers an element horizontally", ["Aligns text", "Adds padding", "Centers an element horizontally", "Adds borders"]),
    ("Which property is used to set the background color of an element?", "background-color", ["background", "color", "background-color", "bgcolor"]),
    ("What does `position: absolute;` do?", "Positions an element relative to its closest positioned ancestor", ["Positions an element relative to its closest positioned ancestor", "Positions an element relative to the page", "Hides the element", "Makes the element float"]),
    ("How can you make a list horizontal in CSS?", "Set `display: inline;` on `<li>`", ["Set `display: block;` on `<li>`", "Set `display: inline;` on `<li>`", "Set `display: inline-block;` on `<ul>`", "Set `float: left;` on `<ul>`"]),
    ("Which CSS property is used to change the font size?", "font-size", ["font-size", "text-size", "font", "text-style"]),
    ("How do you create a grid layout in CSS?", "Use `display: grid;`", ["Use `display: block;`", "Use `display: flex;`", "Use `display: grid;`", "Use `position: relative;`"]),
],
'javascript': [
    ("What does `typeof NaN` return?", "number", ["number", "NaN", "undefined", "null"]),
    ("Which of these methods adds a new item to an array?", "push()", ["concat()", "push()", "add()", "append()"]),
    ("What is the purpose of `async` in a function?", "Enables asynchronous operations", ["Declares a variable", "Waits for a function", "Enables asynchronous operations", "None"]),
    ("Which symbol represents 'strict equality'?", "===", ["=", "==", "===", "!=="]),
    ("How is a function expression assigned?", "const func = function()", ["const func()", "const = function()", "func()", "const func = function()"]),
    ("Which method is used to convert a string to an array of characters?", "split()", ["split()", "join()", "slice()", "concat()"]),
    ("What does `setTimeout()` do?", "Executes a function after a specified delay", ["Executes a function immediately", "Executes a function after a specified delay", "Sets a timeout", "None"]),
    ("Which method removes the last element from an array?", "pop()", ["shift()", "pop()", "delete()", "remove()"]),
    ("What does `JSON.stringify()` do?", "Converts an object to a JSON string", ["Converts a string to an object", "Converts an object to a JSON string", "Parses a JSON string", "None"]),
    ("What is the output of `console.log(2 + '2')`?", "'22'", ["'22'", "4", "Error", "undefined"]),
    ("Which of the following is a method to add properties to an object?", "object.property = value", ["object.property = value", "object.addProperty()", "object.add()", "object.set()"]),
    ("How do you prevent a number from being a floating point in JavaScript?", "Use `Math.floor()`", ["Use `Math.round()`", "Use `Math.floor()`", "Use `parseInt()`", "Use `toFixed()`"]),
    ("What does `this` refer to inside an arrow function?", "Lexical context", ["Global context", "Lexical context", "The function itself", "None"]),
    ],
    'powerbi': [
        ("What function is used to create calculated columns in Power BI?", "New Column", ["New Column", "Measure", "New Table", "Calculated Field"]),
        ("Which DAX function is used to return the largest value in a column?", "MAX()", ["MAX()", "MIN()", "SUM()", "AVERAGE()"]),
        ("How can you create a relationship between two tables in Power BI?", "Model view", ["Data view", "Report view", "Model view", "Query view"]),
        ("What is the purpose of using Power Query in Power BI?", "Data transformation and cleaning", ["Data visualization", "Data transformation and cleaning", "Data modeling", "Data analysis"]),
        ("Which type of relationship in Power BI enforces referential integrity?", "One-to-many", ["One-to-one", "Many-to-many", "One-to-many", "Many-to-one"]),
        ("What does the `FILTER` function do in DAX?", "Returns a table that represents a subset of another table", ["Calculates a sum", "Returns a table that represents a subset of another table", "Returns a single value", "Creates a relationship"]),
        ("What is the use of `ALL` function in DAX?", "Removes any filters on a table or column", ["Adds filters", "Removes any filters on a table or column", "Filters data", "Summarizes data"]),
        ("Which visualization type is best for showing the relationship between two numeric variables?", "Scatter Chart", ["Bar Chart", "Pie Chart", "Line Chart", "Scatter Chart"]),
        ("What is the purpose of the `EARLIER` function in DAX?", "Refers to an outer row context", ["Refers to an outer row context", "Calculates an average", "Applies a filter", "Summarizes data"]),
        ("How do you handle null values in Power BI?", "Using the `COALESCE()` function", ["Using the `IF()` function", "Using the `COALESCE()` function", "Using `ISBLANK()`", "Using `NULL()`"])
    ],
    
    'ruby': [
        ("How do you define a class in Ruby?", "class ClassName", ["class ClassName", "def ClassName", "create ClassName", "define ClassName"]),
        ("What is the return value of `nil.to_s` in Ruby?", "An empty string", ["An empty string", "nil", "error", "false"]),
        ("Which method is used to iterate over an array in Ruby?", "each", ["each", "map", "for_each", "loop"]),
        ("What does `yield` do in Ruby?", "Transfers control to the block", ["Returns a value", "Transfers control to the block", "Defines a method", "Defines a block"]),
        ("What is a module in Ruby?", "A collection of methods and constants", ["A class", "A collection of methods and constants", "A method", "A function"]),
        ("How do you include a module into a class in Ruby?", "include ModuleName", ["include ModuleName", "import ModuleName", "extend ModuleName", "require ModuleName"]),
        ("Which method is used to freeze an object in Ruby?", "freeze", ["freeze", "lock", "seal", "stop"]),
        ("How do you define a constant in Ruby?", "CONSTANT_NAME = value", ["CONSTANT_NAME = value", "const CONSTANT_NAME = value", "let CONSTANT_NAME = value", "constant CONSTANT_NAME = value"]),
        ("What is the purpose of `self` in Ruby?", "Refers to the current object", ["Refers to the current object", "Refers to a class", "Refers to a method", "Refers to the parent object"]),
        ("What does the `unless` keyword do in Ruby?", "Executes code if the condition is false", ["Executes code if the condition is false", "Executes code if the condition is true", "Defines a loop", "Defines an exception"])
    ],
    
    'php': [
        ("Which PHP function is used to include a file?", "include", ["include", "require", "include_once", "file_get_contents"]),
        ("How do you declare a constant in PHP?", "define('CONSTANT_NAME', value)", ["define('CONSTANT_NAME', value)", "const CONSTANT_NAME = value", "constant CONSTANT_NAME = value", "CONST CONSTANT_NAME = value"]),
        ("What is the default session save path in PHP?", "The system's temporary directory", ["The system's temporary directory", "The current working directory", "The 'sessions' directory", "The 'tmp' directory"]),
        ("Which function is used to start a session in PHP?", "session_start()", ["session_start()", "start_session()", "begin_session()", "session_begin()"]),
        ("How do you declare a variable in PHP?", "$variable_name", ["$variable_name", "var variable_name", "variable_name =", "declare $variable_name"]),
        ("Which PHP function checks if a variable is set?", "isset()", ["isset()", "empty()", "check()", "isnull()"]),
        ("How do you connect to a MySQL database in PHP?", "$conn = new mysqli()", ["$conn = new mysqli()", "$conn = mysql_connect()", "$conn = connect()", "$conn = mysqli_connect()"]),
        ("What is the purpose of `$_POST` in PHP?", "To collect form data after submitting it via POST method", ["To collect form data after submitting it via POST method", "To collect query parameters", "To collect file data", "To collect session data"]),
        ("Which PHP function is used to remove whitespace from the beginning and end of a string?", "trim()", ["trim()", "strip_tags()", "substr()", "chop()"]),
        ("How do you write a comment in PHP?", "// comment", ["// comment", "# comment", "/ comment", "/* comment */"])
    ],
    
    'react': [
        ("What is the default behavior of a functional component in React?", "Returns JSX", ["Returns JSX", "Returns a promise", "Returns an object", "Returns a string"]),
        ("What does the `useEffect` hook do in React?", "Executes side effects in function components", ["Executes side effects in function components", "Fetches data", "Manipulates the DOM", "Controls the component lifecycle"]),
        ("Which method is used to update the state in a functional component?", "useState()", ["useState()", "this.setState()", "setState()", "state.update()"]),
        ("What is the purpose of `React.Fragment`?", "To group elements without adding extra nodes to the DOM", ["To group elements without adding extra nodes to the DOM", "To create a conditional render", "To perform side effects", "To handle events"]),
        ("What does JSX stand for?", "JavaScript XML", ["JavaScript XML", "JavaScript Extension", "Java Syntax X", "JavaScript X"]),
        ("How do you create a ref in React?", "Using `useRef()` or `React.createRef()`", ["Using `useRef()` or `React.createRef()`", "Using `createRef()`", "Using `new Ref()`", "Using `document.getElementById()`"]),
        ("What is the purpose of `key` prop in React?", "To identify each element uniquely in a list", ["To identify each element uniquely in a list", "To bind data to the component", "To manage state", "To trigger re-renders"]),
        ("How do you handle an event in React?", "Using event handlers like `onClick`", ["Using event handlers like `onClick`", "Using `useEffect`", "Using `this` keyword", "Using `event.target`"]),
        ("What does `useContext` hook do?", "Accesses a context value", ["Accesses a context value", "Updates the component state", "Fetches data", "Triggers a side effect"]),
        ("Which lifecycle method is used in class components to handle updates?", "componentDidUpdate()", ["componentDidUpdate()", "componentDidMount()", "shouldComponentUpdate()", "render()"])
    ],
    
    'flask': [
        ("How do you start a Flask app?", "app.run()", ["app.run()", "flask.start()", "runFlask()", "startFlask()"]),
        ("Which method is used to return a response from a Flask route?", "return jsonify()", ["return jsonify()", "return render_template()", "return Response()", "return json()"]),
        ("How do you handle HTTP GET requests in Flask?", "@app.route('/path', methods=['GET'])", ["@app.route('/path', methods=['GET'])", "@app.get('/path')", "@app.route('/path')", "@app.get('/path', methods=['GET'])"]),
        ("What does `render_template()` do in Flask?", "Renders an HTML template", ["Renders an HTML template", "Handles URL routing", "Processes a form", "Sends a JSON response"]),
        ("How do you define a static folder in Flask?", "app = Flask(__name__, static_folder='static')", ["app = Flask(__name__, static_folder='static')", "app = Flask(__name__, static_path='/static')", "app = Flask(__name__)"]),
        ("Which method is used to redirect to a different URL in Flask?", "redirect()", ["redirect()", "url_for()", "redirect_to()", "go_to()"]),
        ("What is the purpose of `session` in Flask?", "Stores user-specific data between requests", ["Stores user-specific data between requests", "Stores global variables", "Handles cookies", "Manages routing"]),
        ("How do you define a URL parameter in Flask?", "<parameter_name>", ["<parameter_name>", "{parameter_name}", "param=parameter_name", "$parameter_name"]),
        ("What is Flask-WTF used for?", "For handling forms in Flask", ["For handling forms in Flask", "For handling templates", "For handling routes", "For handling sessions"]),
        ("How do you define a custom error page in Flask?", "Using `@app.errorhandler()`", ["Using `@app.errorhandler()`", "Using `app.route()`", "Using `app.error()`", "Using `@app.route()`"])
    ]

}

# Sample recommendations (Add your actual recommendations here)
recommendations = {
    'Python': {
        'tutorials': [ 
            "https://www.learnpython.org/", 
        ],
        'Courses': [
            "https://www.coursera.org/learn/python", 
        ],
    },
    'Java': {
        'tutorials': [ 
            "https://www.w3schools.com/java/", 
            "https://www.learnjavaonline.org/"
        ],
        'Courses': [
            "https://www.coursera.org/learn/java-programming", 
            "https://www.udemy.com/course/java-programming-complete-beginner-to-advanced/"
        ],
    },
    'html': {
        'tutorials': [ 
            "https://www.w3schools.com/html/", 
            "https://www.learn-html.org/"
        ],
        'Courses': [
            "https://www.coursera.org/learn/html-css-javascript-for-web-developers", 
            "https://www.udemy.com/course/the-complete-web-development-bootcamp/"
        ],
    },
    'CSS': {
        'tutorials': [ 
            "https://www.w3schools.com/css/", 
            "https://www.learn-css.org/"
        ],
        'Courses': [
            "https://www.coursera.org/learn/advanced-css", 
            "https://www.udemy.com/course/css-the-complete-guide/"
        ],
    },
    'JavaScript': {
        'tutorials': [ 
            "https://www.javascript.info/", 
            "https://www.w3schools.com/js/"
        ],
        'Courses': [
            "https://www.coursera.org/learn/javascript", 
            "https://www.udemy.com/course/the-complete-javascript-course/"
        ],
    },
    'SQL': {
        'tutorials': [
            "https://www.w3schools.com/sql/", 
            "https://www.sqltutorial.org/"
        ],
        'Courses': [
            "https://www.coursera.org/learn/learn-sql", 
            "https://www.udemy.com/course/sql-for-beginners/"
        ],
    },

    'powerbi': {
        'tutorials': [
            "https://docs.microsoft.com/en-us/power-bi/guided-learning/",
            "https://www.edx.org/learn/power-bi"
        ],
        'Courses': [
            "https://www.udemy.com/course/microsoft-power-bi-up-running-with-power-bi-desktop/",
            "https://www.coursera.org/learn/introduction-power-bi"
        ]
    },
    'go': {
        'tutorials': [
            "https://tour.golang.org/",
            "https://golang.org/doc/tutorial/"
        ],
        'Courses': [
            "https://www.udemy.com/course/go-the-complete-developers-guide/",
            "https://www.coursera.org/learn/golang"
        ]
    },
    'ruby': {
        'tutorials': [
            "https://www.ruby-lang.org/en/documentation/",
            "https://learn-ruby.com/"
        ],
        'Courses': [
            "https://www.udemy.com/course/ruby-on-rails-bootcamp/",
            "https://www.codecademy.com/learn/learn-ruby"
        ]
    },
    'php': {
        'tutorials': [
            "https://www.php.net/manual/en/tutorial.php",
            "https://www.w3schools.com/php/"
        ],
        'Courses': [
            "https://www.udemy.com/course/php-for-beginners/",
            "https://www.coursera.org/learn/web-development-with-php"
        ]
    },
    'react': {
        'tutorials': [
            "https://reactjs.org/tutorial/tutorial.html",
            "https://www.freecodecamp.org/news/the-react-handbook-b71c27b0a795/"
        ],
        'Courses': [
            "https://www.udemy.com/course/react-the-complete-guide-incl-redux/",
            "https://www.coursera.org/learn/react-frontend-web-development"
        ]
    },
    'flask': {
        'tutorials': [
            "https://flask.palletsprojects.com/en/2.0.x/tutorial/",
            "https://realpython.com/tutorials/flask/"
        ],
        'Courses': [
            "https://www.udemy.com/course/python-and-flask-bootcamp-create-websites-with-python/",
            "https://www.coursera.org/learn/flask-python-web-development"
        ]
    }

}



for language, data in recommendations.items():
    print(f"{language}:")
    tutorials = data.get('tutorials', [])
    courses = data.get('Courses', [])

    print("  tutorials:")
    for tutorial in tutorials:
        print(f"    - {tutorial}")
    print("  Courses:")
    for course in courses:
        print(f"    - {course}")


# Function to extract text from DOCX files
def extract_text_from_docx(file_path):
    doc = Document(file_path)
    return '\n'.join([para.text for para in doc.paragraphs])

# Function to extract text from PDF files
def extract_text_from_pdf(file_path):
    text = ""
    with fitz.open(file_path) as doc:
        for page in doc:
            text += page.get_text()
    return text

# Function to analyze the resume for skills
def analyze_resume_for_skills(resume_text):
    found_skills = [skill for skill in skills.keys() if skill.lower() in resume_text.lower()]
    return found_skills

# Route for user registration
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = generate_password_hash(request.form['password'])
        
        # Check if username already exists
        if User.query.filter_by(username=username).first():
            flash('Username already exists!')
            return redirect(url_for('register'))

        # Create new user and save to the database
        new_user = User(username=username, password=password)
        db.session.add(new_user)
        db.session.commit()
        flash('Registration successful! Please log in.')
        return redirect(url_for('login'))
    return render_template('register.html')

# Route for user login
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = User.query.filter_by(username=username).first()
        
        if user and check_password_hash(user.password, password):
            session['user_id'] = user.id
            flash('Login successful!')
            return redirect(url_for('upload_resume'))  # Correct route
        else:
            flash('Invalid credentials. Please try again.')

    return render_template('login.html')

# Route for uploading resume
@app.route('/upload', methods=['GET', 'POST'])
def upload_resume():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    if request.method == 'POST':
        resume_file = request.files['resume']
        if resume_file:
            filename = resume_file.filename
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            resume_file.save(file_path)

            # Extract text based on file type
            if filename.endswith('.docx'):
                resume_text = extract_text_from_docx(file_path)
            elif filename.endswith('.pdf'):
                resume_text = extract_text_from_pdf(file_path)
            else:
                flash('Invalid file type. Please upload a .docx or .pdf file.')
                return redirect(url_for('upload_resume'))  # Change here

            # Analyze the resume for skills
            found_skills = analyze_resume_for_skills(resume_text)
            session['found_skills'] = found_skills  # Store found skills in session
            
            if found_skills:
                return redirect(url_for('take_mcq'))
            else:
                flash('No relevant skills found in the resume.')
                return redirect(url_for('upload_resume'))  # Change here

    return render_template('upload.html')

@app.route('/mcq', methods=['GET', 'POST'])
def take_mcq():
    if 'found_skills' not in session:
        return redirect(url_for('upload_resume'))  # Redirect to upload resume page if no skills found in session

    skill_results = {}

    # Handle MCQ submission when POST request is made
    if request.method == 'POST':
        for skill in session['found_skills']:
            score = 0  # Initialize score for the current skill
            # Get the answers for the specific skill
            for index, (question, correct_answer, choices) in enumerate(skills.get(skill, [])):
                # Use the index to access the correct input name
                user_answer = request.form.get(f'user_answers_{skill}_{index}')
                if user_answer == correct_answer:
                    score += 1  # Increment score for correct answer

            # Convert to percentage and store in skill_results
            skill_results[skill] = (score / len(skills.get(skill, []))) * 100 if skills.get(skill) else 0  

        session['skill_results'] = skill_results  # Store results in session
        return redirect(url_for('show_scores'))  # Redirect to the scores page

    # Prepare MCQ questions for the skills found (Only pass relevant skills questions)
    questions = {skill: skills.get(skill, []) for skill in session['found_skills']}

    # Prepare questions with indices for easy access in the template
    indexed_questions = {skill: list(enumerate(questions[skill])) for skill in questions}

    return render_template('mcq.html', questions=indexed_questions)


@app.route('/rank')
def rank():
    if df is None:
        flash("Programming languages ranking data is unavailable.")
        return redirect(url_for('home'))
    languages_data = df[['Programming Language', 'Usage (%)']].to_dict(orient='records')
    return render_template('info.html', languages_data=languages_data)



# Route for showing the scores after MCQs
@app.route('/scores')
def show_scores():
    skill_results = session.get('skill_results', {})
    recommendations_for_skills = {}

    # Loop through each skill and their score
    for skill, score in skill_results.items():
        if skill in recommendations:
            skill_recommendations = recommendations.get(skill, {})

            if score < 50:
                tutorials = skill_recommendations.get('tutorials', [])
                if tutorials:
                    recommendations_for_skills[skill] = {'type': 'tutorials', 'links': tutorials}
                else:
                    recommendations_for_skills[skill] = {'type': 'tutorials', 'message': 'No tutorials available for this skill.'}
            elif 50 <= score <= 70:
                courses = skill_recommendations.get('Courses', [])
                if courses:
                    recommendations_for_skills[skill] = {'type': 'Courses', 'links': courses}
                else:
                    recommendations_for_skills[skill] = {'type': 'Courses', 'message': 'No courses available for this skill.'}
            else:
                recommendations_for_skills[skill] = {'type': 'Praise', 'message': 'Great job! Keep up the good work.'}

    # Save the scores and recommendations to the database if user is logged in
    if 'user_id' in session:
        user = User.query.get(session['user_id'])
        if user:
            user.previous_scores = skill_results
            user.recommendations = recommendations_for_skills
            db.session.commit()  # Save changes to the database

    # Determine if high score exists for shooting star effect
    high_score = any(score > 90 for score in skill_results.values())

    # Render the template with the recommendations
    return render_template(
        'scores.html', 
        skill_results=skill_results, 
        recommendations=recommendations_for_skills, 
        high_score=high_score
    )



# Route for the home page (login page or dashboard if logged in)
@app.route('/')
def home():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return render_template('home.html')

# Route for the dashboard (to show previous scores and recommendations)
@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))  # Redirect to login if not logged in
    
    user = User.query.get(session['user_id'])
    previous_scores = user.previous_scores
    recommendations = user.recommendations

    return render_template('dashboard.html', previous_scores=previous_scores, recommendations=recommendations)



# Route for logging out
@app.route('/logout')
def logout():
    session.pop('user_id', None)
    session.pop('found_skills', None)
    session.pop('skill_results', None)
    flash('You have been logged out.')
    return redirect(url_for('login'))

if __name__ == '__main__':
    with app.app_context():
        db.create_all()  # This should work within the context
    app.run(debug=True)
