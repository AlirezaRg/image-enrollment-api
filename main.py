from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import HTMLResponse
from PIL import Image
import pandas as pd
import uvicorn
import os

app = FastAPI()

PHOTO_DIR = "EnrollPhoto"
EXCEL_FILE = "Staff.xlsx"

os.makedirs(PHOTO_DIR, exist_ok=True)

# ساخت اسم استاندارد عکس

def format_filename(user_id):
    return f"LF{int(user_id):08d}.jpg"


# صفحه اصلی HR

@app.get("/", response_class=HTMLResponse)
def home():

    return """
    <html>
    <head>
        <title>HR Face Manager</title>
        <style>
            body{
                font-family: Arial;
                background:#f4f4f4;
                padding:40px;
            }

            .box{
                background:white;
                width:400px;
                padding:30px;
                border-radius:10px;
                box-shadow:0 0 10px rgba(0,0,0,0.1);
                margin:auto;
            }

            input{
                width:100%;
                padding:10px;
                margin-top:10px;
            }

            button{
                width:100%;
                padding:12px;
                margin-top:15px;
                border:none;
                cursor:pointer;
                font-size:16px;
                border-radius:5px;
            }

            .add{
                background:#28a745;
                color:white;
            }

            .delete{
                background:#dc3545;
                color:white;
            }

            h2{
                text-align:center;
            }
        </style>
    </head>

    <body>

        <div class="box">
            <h2>HR Face Manager</h2>

            <form action="/add" method="post" enctype="multipart/form-data">

                <input type="number" name="user_id" placeholder="Personnel Code" required>

                <input type="text" name="name" placeholder="Employee Name" required>

                <input type="file" name="file" accept="image/*" required>

                <button class="add" type="submit">
                    Register Employee
                </button>

            </form>

            <hr>

            <form action="/delete" method="post">

                <input type="number" name="user_id" placeholder="Personnel Code" required>

                <button class="delete" type="submit">
                    Delete Employee
                </button>

            </form>

        </div>

    </body>
    </html>
    """


# افزودن کارمند

@app.post("/add")
async def add_user(
    user_id: int = Form(...),
    name: str = Form(...),
    file: UploadFile = File(...)
):

    # تبدیل عکس
    img = Image.open(file.file).convert("RGB")
    img = img.resize((480, 640))

    filename = format_filename(user_id)

    save_path = os.path.join(PHOTO_DIR, filename)

    img.save(save_path, "JPEG", quality=90)

    # ساخت یا آپدیت اکسل
    if os.path.exists(EXCEL_FILE):
        df = pd.read_excel(EXCEL_FILE)
    else:
        df = pd.DataFrame(columns=["ID", "Name"])

    # حذف رکورد قبلی
    df = df[df["ID"] != user_id]

    # اضافه رکورد جدید
    df.loc[len(df)] = [user_id, name]

    df.to_excel(EXCEL_FILE, index=False)

    return {
        "status": "Employee Registered",
        "user_id": user_id,
        "photo": filename
    }


# حذف کارمند

@app.post("/delete")
def delete_user(user_id: int = Form(...)):

    # حذف از اکسل
    if os.path.exists(EXCEL_FILE):

        df = pd.read_excel(EXCEL_FILE)

        df = df[df["ID"] != user_id]

        df.to_excel(EXCEL_FILE, index=False)

    # حذف عکس
    filename = format_filename(user_id)

    photo_path = os.path.join(PHOTO_DIR, filename)

    if os.path.exists(photo_path):
        os.remove(photo_path)

    return {
        "status": "Employee Deleted",
        "user_id": user_id
    }
if __name__ == "__main__":

    uvicorn.run(
        app,
        host="127.0.0.1",
        port=8000
    )


# اجرای سرور
