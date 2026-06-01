from flask import Flask, render_template, request, redirect, url_for
import pymysql
import os
from werkzeug.utils import secure_filename
app = Flask(__name__)


@app.route("/update/<int:id>", methods=['POST'])
def update(id):
    conn = get_db()
    cursor = conn.cursor()

    title = request.form['title']
    description = request.form['description']
    price = request.form['price']
    professor = request.form['professor']

    video = request.files['video']

    if video and video.filename != "":
        from werkzeug.utils import secure_filename
        import os

        filename = secure_filename(video.filename)
        filepath = os.path.join("static/videos", filename)
        video.save(filepath)

        query = """
        UPDATE courses SET 
        title=%s,
        description=%s,
        price=%s,
        video=%s,
        professor=%s
        WHERE id=%s
        """
        cursor.execute(query, (title, description, price, filename, professor, id))

    else:
        query = """
        UPDATE courses SET 
        title=%s,
        description=%s,
        price=%s,
        professor=%s
        WHERE id=%s
        """
        cursor.execute(query, (title, description, price, professor, id))

    conn.commit()
    conn.close()

    return redirect('/courses')



@app.route("/edit_show/<int:id>")
def edit(id):
    conn = get_db()
    cursor = conn.cursor(pymysql.cursors.DictCursor)
    query = "SELECT * FROM courses WHERE id = %s "
    cursor.execute(query,(id,))
    course = cursor.fetchone()
    return render_template("edit.html", course=course)


@app.route("/delete/<int:id>")
def delete(id):
    conn=get_db()
    cursor = conn.cursor()
    query = "DELETE FROM courses WHERE id = %s"
    cursor.execute(query,(id,))
    conn.commit()
    return redirect("/courses")




@app.route("/watch/<int:id>")
def watch(id):
    conn = get_db()
    cursor = conn.cursor(pymysql.cursors.DictCursor)

    cursor.execute("SELECT * FROM courses WHERE id=%s", (id,))
    course = cursor.fetchone()

    conn.close()

    print(course)
    if not course:
        return "Course not found"
    return render_template("watch.html", course=course)



UPLOAD_FOLDER ="static/videos"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
os.makedirs(UPLOAD_FOLDER, exist_ok=True)




@app.route("/courses", methods=["POST"])
def create():
    conn = get_db()
    cursor = conn.cursor()
    title = request.form['title']
    description = request.form['description']
    price = request.form['price']
    # get file
    video = request.files['video']
     # check if user selected file
    if video.filename == "":
        return "No video selected"
     # make filename safe
    filename = video.filename   # example: myvideo.mp4
    filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)

    video.save(filepath)
    professor = request.form['professor']
    # save path to database
    query = "INSERT INTO courses(title,description,price,video_url,professor) VALUE (%s,%s,%s,%s,%s)"
    cursor.execute(query,(title,description,price,filename,professor))
    conn.commit()
    return redirect("courses")


@app.route("/show")
def show():
    return render_template("add_course.html")



@app.route("/courses")
def courses():
    conn = get_db()
    cursor = conn.cursor(pymysql.cursors.DictCursor)
    query = "SELECT * FROM `courses`"
    cursor.execute(query)
    courses = cursor.fetchall()
    return render_template("courses.html", courses=courses)



@app.route("/")
def home():

    return render_template("home.html") 


def get_db():
    name = pymysql.connect(
        host="localhost",
        user="root",
        passwd="",
        database="class"
    ) 
    return name


if __name__ == "__main__":
    app .run(debug=True, port=5002)


