from flask import Flask, render_template, request, jsonify, session # type: ignore
from flask_sqlalchemy import SQLAlchemy # type: ignore
import sqlite3, os, signal
import modules.excelHandler as e


app = Flask(__name__)
app.secret_key = "super_secret_key"
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DATABASE = os.path.join(BASE_DIR, './database/THI_DUA_DB.db')
connections = {}


def get_connection():
    sid = session.get("sid")
    if sid and sid in connections:
        return connections[sid]
    else:
        con = sqlite3.connect(DATABASE, timeout=10, check_same_thread=False)
        con.isolation_level = None
        con.execute("BEGIN;")
        sid = str(id(con))
        session["sid"] = sid
        connections[sid] = con
        print("Bắt đầu transaction:", sid)
        return con

def execute_db(query, args=()):
    con = get_connection()
    cur = con.cursor()
    cur.execute(query, args)
    affected = cur.rowcount
    return affected

def end_transaction(con, commit=True):
    if commit:
        con.commit()
        con.close()
        print("Kết thúc transaction:", session["sid"])
    else:
        con.rollback()

def query_db(query, args=(), one=False):
    con = sqlite3.connect(DATABASE)
    cur = con.cursor()
    cur.execute(query, args)
    rv = cur.fetchall()
    con.close()
    return (rv[0] if rv else None) if one else rv

def load_report_table(date, id_class):
    query = (   "SELECT DM.ID_DANH_MUC, F2.DIEM FROM DANH_MUC AS DM "
                "LEFT JOIN "
                    "(SELECT  HT.ID_DANH_MUC, F1.ID_LOP, F1.ID_VI_PHAM, F1.NGAY_VI_PHAM, sum(F1.DIEM_VI_PHAM) AS DIEM FROM 	"
                        "(SELECT * FROM CHU_THE_VI_PHAM AS CTVP "
                        "LEFT JOIN CHU_THE AS CT ON CTVP.ID_CHU_THE = CT.ID_CHU_THE "
                        "WHERE CTVP.NGAY_VI_PHAM = '{date}' AND CT.ID_LOP = {id_class}) AS F1 "
                    "LEFT JOIN HINH_THUC_VI_PHAM AS HT ON HT.ID_VI_PHAM = F1.ID_VI_PHAM "
                    "GROUP BY HT.ID_DANH_MUC) AS F2 ON F2.ID_DANH_MUC = DM.ID_DANH_MUC").format(date=date, id_class=id_class)
    sum_table = query_db(query)
    return sum_table
       
@app.route("/category", methods=["POST"])
def get_category_detail():
    category_id = request.form.get("id_danh_muc")
    category_detail = query_db("SELECT * FROM HINH_THUC_VI_PHAM WHERE ID_DANH_MUC = ?", [category_id])
    html = render_template("category_detail.html", category_detail=category_detail)
    return jsonify({"html": html})

@app.route("/category-detail-score", methods=["POST"])
def get_category_detail_score():
    category_detail_id = request.form.get("id_hinh_thuc")
    category_detail = query_db("SELECT * FROM HINH_THUC_VI_PHAM WHERE ID_VI_PHAM = ?", [category_detail_id], one=True)
    return jsonify({"score": category_detail[2]})

@app.route("/fault-detail", methods=["POST"])
def get_fault_detail():
    opt1 = request.form.get("opt1")
    opt2 = request.form.get("opt2")
    query = ("SELECT CTVP.ID_CHU_THE, CTVP.ID_VI_PHAM, L.TEN_LOP, CT.TEN_DOI_TUONG, HT.NOI_DUNG, CTVP.DIEN_GIAI, CTVP.NGAY_VI_PHAM, CTVP.DIEM_VI_PHAM " \
            "FROM CHU_THE_VI_PHAM AS CTVP, CHU_THE AS CT, LOP AS L, HINH_THUC_VI_PHAM AS HT " \
            "WHERE CTVP.ID_CHU_THE = CT.ID_CHU_THE AND CT.ID_LOP = L.ID_LOP AND CTVP.ID_VI_PHAM = HT.ID_VI_PHAM {opt1} {opt2}").format(opt1=opt1, opt2=opt2)
    fault_detail = query_db(query)
    table_fault = render_template("fault_detail.html", fault_detail=fault_detail)
    return jsonify({"table_fault": table_fault})

@app.route("/delete-fault", methods=["POST"])
def delete_fault():
    id = request.form.get("id")
    query = []
    query.append(("DELETE FROM CHU_THE_VI_PHAM WHERE ID_CHU_THE = {id}").format(id=id))
    query.append(("DELETE FROM CHU_THE WHERE ID_CHU_THE = {id}").format(id=id))
    for q in query:
        execute_db(q)
    return jsonify({'status': 'Đã xoá xong!'})

@app.route("/edit-fault", methods=["POST"])
def edit_fault():
    id = request.form.get("id")
    query = ("SELECT CTVP.ID_CHU_THE, L.ID_LOP, CT.TEN_DOI_TUONG, CTVP.NGAY_VI_PHAM, HT.ID_DANH_MUC, CTVP.ID_VI_PHAM, HT.NOI_DUNG, CTVP.DIEM_VI_PHAM, CTVP.DIEN_GIAI "
    "FROM CHU_THE_VI_PHAM AS CTVP, CHU_THE AS CT, LOP AS L, HINH_THUC_VI_PHAM AS HT "
    "WHERE CTVP.ID_CHU_THE = CT.ID_CHU_THE AND CT.ID_LOP = L.ID_LOP AND CTVP.ID_VI_PHAM = HT.ID_VI_PHAM AND CTVP.ID_CHU_THE = {id}").format(id=id)
    fault_row = query_db(query, one=True)
    category_detail = query_db("SELECT * FROM HINH_THUC_VI_PHAM WHERE ID_DANH_MUC = ?", [fault_row[4]])
    html = render_template("category_detail.html", category_detail=category_detail)
    return jsonify({
            "fault_row": fault_row,
            "html": html
            })

@app.route("/update-fault", methods=["POST"])
def update_fault():
    data = request.get_json()
    query = []
    query.append(("UPDATE CHU_THE_VI_PHAM SET ID_VI_PHAM = {id_vi_pham}, NGAY_VI_PHAM = '{ngay_vi_pham}', DIEN_GIAI = '{dien_giai}', DIEM_VI_PHAM = {diem_vi_pham} "
            "WHERE ID_CHU_THE = {id_chu_the};").format(id_chu_the=data.get('id_chu_the'),id_vi_pham=data.get('id_vi_pham'), ngay_vi_pham = data.get('ngay_vi_pham'),dien_giai=data.get('dien_giai'), diem_vi_pham = data.get('diem_vi_pham')))
    query.append(("UPDATE CHU_THE SET TEN_DOI_TUONG = '{ten_doi_tuong}', ID_LOP = {id_lop} "
            "WHERE ID_CHU_THE = {id_chu_the};").format(id_chu_the=data.get('id_chu_the'),ten_doi_tuong=data.get('ten_doi_tuong'), id_lop = data.get('id_lop')))
    for q in query:
        execute_db(q)
    return jsonify({'status': 'Đã cập nhật xong!'})

@app.route("/load-id-hs", methods=["POST"])
def load_id_subject():
    max_id_subject = query_db("WITH RECURSIVE numbers(n) AS (SELECT 1 UNION ALL SELECT n+1 FROM numbers WHERE n <= (SELECT MAX(ID_CHU_THE)+1 FROM CHU_THE)) SELECT n AS first_missing FROM numbers WHERE n NOT IN (SELECT ID_CHU_THE FROM CHU_THE) LIMIT 1;")
    return jsonify({"max_id_subject": max_id_subject})

@app.route("/insert-fault", methods=["POST"])
def insert_fault():
    data = request.get_json()
    query = []
    query.append(("INSERT INTO CHU_THE (ID_CHU_THE, TEN_DOI_TUONG, ID_LOP) VALUES ({id_chu_the}, '{ten_doi_tuong}', {id_lop});").format(id_chu_the=data.get('id_chu_the'),ten_doi_tuong=data.get('ten_doi_tuong'), id_lop = data.get('id_lop')))
    query.append(("INSERT INTO CHU_THE_VI_PHAM (ID_CHU_THE, ID_VI_PHAM, NGAY_VI_PHAM, DIEN_GIAI, DIEM_VI_PHAM) VALUES ({id_chu_the}, {id_vi_pham}, '{ngay_vi_pham}', '{dien_giai}', {diem_vi_pham});").format(id_chu_the=data.get('id_chu_the'),id_vi_pham=data.get('id_vi_pham'), ngay_vi_pham = data.get('ngay_vi_pham'),dien_giai=data.get('dien_giai'), diem_vi_pham = data.get('diem_vi_pham')))
    for q in query:
        execute_db(q)
    return jsonify({'status': 'Đã thêm dữ liệu vào!'})

@app.route("/commit", methods=["POST"])
def release_checkpoint():
    sid = session.get("sid")
    con = connections.get(sid)
    end_transaction(con, commit=True)
    connections.pop(sid, None)
    session.pop("sid", None)
    return jsonify({'status': 'Đã commit!'})

@app.route("/rollback", methods=["POST"])
def rollback_checkpoint():
    sid = session.get("sid")
    con = connections.get(sid)
    end_transaction(con, commit=False)
    return jsonify({'status': 'Đã hoàn tác!'})

def shutdown_server():
    pid = os.getpid()
    os.kill(pid, signal.SIGINT)
    
@app.get('/shutdown')
def shutdown():
    shutdown_server()
    return jsonify({'status': 'Server shutting down...'})

@app.route("/")
def main():
    category = query_db('SELECT * FROM DANH_MUC')
    classes = query_db('SELECT * FROM LOP')
    return render_template('index.html', categories=category, classes=classes)

@app.route("/export-score", methods=["POST"])
def load_sum_score():
    date_list = request.get_json()
    class_list = query_db("SELECT * FROM LOP ORDER BY TEN_LOP")
    result = []
    for c in class_list:
        for d in date_list:
            result.append(load_report_table(d, c[0]))
    
    e.export_excel_file(class_list, date_list, result)

    
    return jsonify({'status': 'Processing...'})

if __name__ == "__main__":
    app.run()