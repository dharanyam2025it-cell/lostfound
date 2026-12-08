from flask import Flask, render_template, request, redirect, session, send_from_directory
import os

app = Flask(__name__)
app.secret_key = "supersecretkey"   # session work ஆக secret key தேவை

UPLOAD_FOLDER = os.path.join(os.getcwd(), 'uploads')
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER


# HOME
@app.route("/")
def home():
    return render_template("home.html")

# REGISTER
@app.route("/register", methods=["GET","POST"])
def register():

    if request.method=="POST":

        username=request.form["username"]
        email=request.form["email"]
        password=request.form["password"]

        with open("users.txt","a") as f:
            f.write(username+","+email+","+password+"\n")

        return redirect("/login")

    return render_template("register.html")

# LOGIN
@app.route("/login", methods=["GET","POST"])
def login():

    if request.method=="POST":

        username=request.form["username"]
        password=request.form["password"]

        with open("users.txt","r") as f:
            users=f.readlines()

        for u in users:
            data=u.strip().split(",")

            if data[0]==username and data[2]==password:
                session["user"] = username   # ✅ store session
                return redirect("/")

    return render_template("login.html")

# REPORT ITEM
@app.route("/report", methods=["GET","POST"])

def report():
    if "user" not in session:   # check login
        return redirect("/login")

    if request.method=="POST":

        name=request.form["name"]
        description=request.form["description"]
        location=request.form["location"]
        contact=request.form["contact"]
        type=request.form["type"]

        image=request.files["image"]
        filename=image.filename
        image.save(os.path.join(app.config["UPLOAD_FOLDER"],filename))

        with open("items.txt","a") as f:
            f.write(name+"|"+description+"|"+location+"|"+contact+"|"+type+"|"+filename+"\n")

        return redirect("/items")

    return render_template("report.html")

# VIEW ITEMS

@app.route("/items")

def items():

    if "user" not in session:   # check login
        return redirect("/login")

    items=[]
    alert=False
    
    try:
        with open("items.txt","r") as f:
            lines=f.readlines()
    except:
        lines=[]

    for line in lines:
        data=line.strip().split("|")

        name=data[0]
        description=data[1]
        location=data[2]
        contact=data[3]
        type=data[4]
        image=data[5]

        match=False

        for other in lines:
            other_data=other.strip().split("|")

            if name.lower()==other_data[0].lower() and type!=other_data[4]:
                match=True
                alert=True

        items.append([name,description,location,contact,type,image,match])

    return render_template("items.html",items=items,alert=alert)
# DELETE ITEM
@app.route("/delete/<int:index>")
def delete(index):

    with open("items.txt","r") as f:
        lines=f.readlines()

    lines.pop(index)

    with open("items.txt","w") as f:
        f.writelines(lines)

    return redirect("/items")

# EDIT ITEM
@app.route("/edit/<int:index>", methods=["GET","POST"])
def edit(index):

    with open("items.txt","r") as f:
        lines=f.readlines()

    item=lines[index].strip().split("|")

    if request.method=="POST":

        name=request.form["name"]
        description=request.form["description"]
        location=request.form["location"]
        contact=request.form["contact"]

        item[0]=name
        item[1]=description
        item[2]=location
        item[3]=contact

        lines[index]="|".join(item)+"\n"

        with open("items.txt","w") as f:
            f.writelines(lines)

        return redirect("/items")

    return render_template("edit.html",item=item,index=index)

@app.route("/logout")
def logout():
    session.pop("user", None)   # remove session
    return redirect("/login")

@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

if __name__=="__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
    
    