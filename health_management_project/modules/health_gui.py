# AI 사용 주석
# AI 종류: Claude
# 사용 목적: tkinter 화면 코드 작성
# 사용한 사람: (이름 입력)
# 사용 날짜: 2026-11-30

import os
import tkinter as tk
from tkinter import ttk, messagebox

from modules import health_db
from modules.health_db import HealthRecord
from modules.health_logic import HealthManager


class HealthManagerGUI:

    def __init__(self, root):
        self.root = root
        self.root.title("BMI 건강정보 관리 시스템")
        self.root.geometry("820x520")

        self.manager = HealthManager()
        self.selected_id = None

        # 입력창
        tk.Label(root, text="이름").grid(row=0, column=0, padx=5, pady=5)
        self.name_entry = tk.Entry(root)
        self.name_entry.grid(row=0, column=1)

        tk.Label(root, text="출생년도").grid(row=0, column=2)
        self.birth_entry = tk.Entry(root)
        self.birth_entry.grid(row=0, column=3)

        tk.Label(root, text="성별").grid(row=0, column=4)
        self.gender_combo = ttk.Combobox(root, values=["남", "여"], width=8, state="readonly")
        self.gender_combo.grid(row=0, column=5)

        tk.Label(root, text="키(cm)").grid(row=1, column=0, pady=5)
        self.height_entry = tk.Entry(root)
        self.height_entry.grid(row=1, column=1)

        tk.Label(root, text="몸무게(kg)").grid(row=1, column=2)
        self.weight_entry = tk.Entry(root)
        self.weight_entry.grid(row=1, column=3)

        # 버튼
        tk.Button(root, text="등록", width=10, command=self.add_record).grid(row=2, column=0, pady=5)
        tk.Button(root, text="수정", width=10, command=self.update_record).grid(row=2, column=1)
        tk.Button(root, text="삭제", width=10, command=self.delete_record).grid(row=2, column=2)
        tk.Button(root, text="초기화", width=10, command=self.clear_entries).grid(row=2, column=3)

        # 검색
        tk.Label(root, text="검색").grid(row=3, column=0, pady=5)
        self.search_entry = tk.Entry(root)
        self.search_entry.grid(row=3, column=1)
        tk.Button(root, text="검색", command=self.search_record).grid(row=3, column=2)
        tk.Button(root, text="전체 목록", command=self.show_list).grid(row=3, column=3)

        # 목록
        columns = ("id", "name", "birth", "gender", "height", "weight", "bmi", "status")
        names = ("식별번호", "이름", "출생년도", "성별", "키", "몸무게", "BMI", "비만도")

        self.tree = ttk.Treeview(root, columns=columns, show="headings", height=12)
        for i in range(len(columns)):
            self.tree.heading(columns[i], text=names[i])
            self.tree.column(columns[i], width=95, anchor="center")
        self.tree.grid(row=4, column=0, columnspan=6, padx=10, pady=5)
        self.tree.bind("<<TreeviewSelect>>", self.select_record)

        # 파일 저장, 불러오기, 통계
        tk.Label(root, text="파일 형식").grid(row=5, column=0, pady=5)
        self.file_combo = ttk.Combobox(root, values=["json", "csv", "txt", "pkl"], width=8, state="readonly")
        self.file_combo.set("json")
        self.file_combo.grid(row=5, column=1)
        tk.Button(root, text="저장", command=self.save_file).grid(row=5, column=2)
        tk.Button(root, text="불러오기", command=self.load_file).grid(row=5, column=3)
        tk.Button(root, text="통계", command=self.show_statistics).grid(row=5, column=4)

        self.show_list()

    # 목록 보여주기
    def show_list(self, records=None):
        if records is None:
            records = self.manager.get_all_records()

        for item in self.tree.get_children():
            self.tree.delete(item)

        for r in records:
            self.tree.insert("", "end", iid=r.id, values=(
                r.id, r.name, r.birth_year, r.gender,
                r.height, r.weight, r.bmi, r.status))

    # 등록
    def add_record(self):
        try:
            name = self.name_entry.get()
            birth_year = int(self.birth_entry.get())
            gender = self.gender_combo.get()
            height = float(self.height_entry.get())
            weight = float(self.weight_entry.get())
        except ValueError:
            messagebox.showwarning("입력 오류", "출생년도, 키, 몸무게는 숫자로 입력해주세요.")
            return

        if name == "" or gender == "":
            messagebox.showwarning("입력 오류", "이름과 성별을 입력해주세요.")
            return

        if self.manager.add_record(name, birth_year, gender, height, weight):
            messagebox.showinfo("등록", "등록되었습니다.")
            self.show_list()
            self.clear_entries()
        else:
            messagebox.showwarning("등록 실패", "이미 등록된 사람이거나 키, 몸무게가 올바르지 않습니다.")

    # 목록에서 선택하면 입력창에 표시
    def select_record(self, event):
        selected = self.tree.selection()
        if len(selected) == 0:
            return

        values = self.tree.item(selected[0], "values")

        self.clear_entries()
        self.selected_id = values[0]
        self.name_entry.insert(0, values[1])
        self.birth_entry.insert(0, values[2])
        self.gender_combo.set(values[3])
        self.height_entry.insert(0, values[4])
        self.weight_entry.insert(0, values[5])

    # 수정 (키, 몸무게만 수정 가능)
    def update_record(self):
        if self.selected_id is None:
            messagebox.showwarning("선택 오류", "수정할 사람을 먼저 선택해주세요.")
            return

        try:
            height = float(self.height_entry.get())
            weight = float(self.weight_entry.get())
        except ValueError:
            messagebox.showwarning("입력 오류", "키와 몸무게는 숫자로 입력해주세요.")
            return

        if self.manager.update_record(self.selected_id, height, weight):
            messagebox.showinfo("수정", "수정되었습니다.")
            self.show_list()
            self.clear_entries()
        else:
            messagebox.showwarning("수정 실패", "키와 몸무게는 0보다 커야 합니다.")

    # 삭제
    def delete_record(self):
        if self.selected_id is None:
            messagebox.showwarning("선택 오류", "삭제할 사람을 먼저 선택해주세요.")
            return

        if messagebox.askyesno("삭제 확인", "정말 삭제할까요?"):
            self.manager.delete_record(self.selected_id)
            self.show_list()
            self.clear_entries()

    # 검색 (식별번호 또는 이름)
    def search_record(self):
        keyword = self.search_entry.get()

        record = self.manager.search_by_id(keyword)
        if record is not None:
            result = [record]
        else:
            result = self.manager.search_by_name(keyword)

        self.show_list(result)

        if len(result) == 0:
            messagebox.showinfo("검색", "검색된 정보가 없습니다.")

    # 입력창 비우기
    def clear_entries(self):
        self.name_entry.delete(0, tk.END)
        self.birth_entry.delete(0, tk.END)
        self.gender_combo.set("")
        self.height_entry.delete(0, tk.END)
        self.weight_entry.delete(0, tk.END)
        self.selected_id = None

    # 파일 저장 (health_db.py의 저장 기능 사용)
    def save_file(self):
        if len(self.manager.records) == 0:
            messagebox.showwarning("저장 오류", "저장할 정보가 없습니다.")
            return

        db = health_db.HealthManager()
        db.records = [r.to_dict() for r in self.manager.records]
        db.save_data(self.file_combo.get())

        messagebox.showinfo("저장", "저장되었습니다.")

    # 파일 불러오기 (health_db.py의 불러오기 기능 사용)
    def load_file(self):
        file_type = self.file_combo.get()

        if not os.path.exists("data/health_data." + file_type):
            messagebox.showwarning("불러오기 오류", "저장된 파일이 없습니다.")
            return

        db = health_db.HealthManager()
        db.load_data(file_type)

        if len(db.records) == 0:
            messagebox.showwarning("불러오기 오류", "파일을 읽지 못했습니다.")
            return

        records = []
        for d in db.records:
            records.append(HealthRecord(
                d["id"], d["name"], int(d["birth_year"]), d["gender"],
                float(d["height"]), float(d["weight"]), float(d["bmi"]), d["status"]))

        self.manager.records = records
        self.show_list()
        self.clear_entries()
        messagebox.showinfo("불러오기", "불러왔습니다.")

    # 통계
    def show_statistics(self):
        s = self.manager.get_statistics()

        if s is None:
            messagebox.showinfo("통계", "등록된 정보가 없습니다.")
            return

        text = "전체 인원수: " + str(s["count"]) + "명\n"
        text += "평균 키: " + str(s["avg_height"]) + "cm\n"
        text += "평균 몸무게: " + str(s["avg_weight"]) + "kg\n"
        text += "평균 BMI: " + str(s["avg_bmi"]) + "\n"
        text += "키 표준편차: " + str(s["height_sd"]) + "\n"
        text += "몸무게 표준편차: " + str(s["weight_sd"]) + "\n"
        text += "BMI 표준편차: " + str(s["bmi_sd"])

        messagebox.showinfo("통계", text)