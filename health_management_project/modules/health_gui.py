# AI 사용 주석
# AI 종류: Claude
# 사용 목적: tkinter 화면 코드 작성
# 사용한 사람: (이름 입력)
# 사용 날짜: 2026-11-30

import tkinter as tk
from tkinter import ttk, messagebox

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

        # 프로그램을 켜면 저장해 둔 json 파일을 자동으로 불러온다.
        self.manager.load_data("json")
        self.show_list()

    # 등록, 수정, 삭제 후에는 json 파일에 자동 저장한다.
    def auto_save(self):
        self.manager.save_data("json")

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

    # 입력창의 값 가져오기 (숫자가 아니면 ValueError)
    def get_inputs(self):
        name = self.name_entry.get().strip()
        birth_year = int(self.birth_entry.get())
        gender = self.gender_combo.get()
        height = float(self.height_entry.get())
        weight = float(self.weight_entry.get())
        return name, birth_year, gender, height, weight

    # 등록
    def add_record(self):
        try:
            name, birth_year, gender, height, weight = self.get_inputs()
        except ValueError:
            messagebox.showwarning("입력 오류", "출생년도, 키, 몸무게는 숫자로 입력해주세요.")
            return

        if name == "" or gender == "":
            messagebox.showwarning("입력 오류", "이름과 성별을 입력해주세요.")
            return

        if self.manager.add_record(name, birth_year, gender, height, weight):
            self.auto_save()
            messagebox.showinfo("등록", "등록되었습니다.")
            self.show_list()
            self.clear_entries()
        else:
            messagebox.showwarning(
                "등록 실패",
                "이미 등록된 사람이거나 입력 범위가 올바르지 않습니다.\n"
                "(출생년도 1900~올해, 키 50~300, 몸무게 10~500)")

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

    # 수정 (입력창에 있는 값으로 모두 수정)
    def update_record(self):
        if self.selected_id is None:
            messagebox.showwarning("선택 오류", "수정할 사람을 먼저 선택해주세요.")
            return

        try:
            name, birth_year, gender, height, weight = self.get_inputs()
        except ValueError:
            messagebox.showwarning("입력 오류", "출생년도, 키, 몸무게는 숫자로 입력해주세요.")
            return

        if self.manager.update_record(self.selected_id, height, weight, name, birth_year, gender):
            self.auto_save()
            messagebox.showinfo("수정", "수정되었습니다.")
            self.show_list()
            self.clear_entries()
        else:
            messagebox.showwarning(
                "수정 실패",
                "다른 사람과 이름, 출생년도가 같거나 입력 범위가 올바르지 않습니다.\n"
                "(출생년도 1900~올해, 키 50~300, 몸무게 10~500)")

    # 삭제
    def delete_record(self):
        if self.selected_id is None:
            messagebox.showwarning("선택 오류", "삭제할 사람을 먼저 선택해주세요.")
            return

        if messagebox.askyesno("삭제 확인", "정말 삭제할까요?"):
            self.manager.delete_record(self.selected_id)
            self.auto_save()
            self.show_list()
            self.clear_entries()

    # 검색 (식별번호 또는 이름, 이름은 일부만 입력해도 됨)
    def search_record(self):
        keyword = self.search_entry.get().strip()

        if keyword == "":
            messagebox.showwarning("검색 오류", "이름이나 식별번호를 입력해주세요.")
            return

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

    # 파일 저장
    def save_file(self):
        if len(self.manager.records) == 0:
            messagebox.showwarning("저장 오류", "저장할 정보가 없습니다.")
            return

        ok, message = self.manager.save_data(self.file_combo.get())

        if ok:
            messagebox.showinfo("저장", message)
        else:
            messagebox.showerror("저장 오류", message)

    # 파일 불러오기
    def load_file(self):
        ok, message = self.manager.load_data(self.file_combo.get())

        if ok:
            self.show_list()
            self.clear_entries()
            messagebox.showinfo("불러오기", message)
        else:
            messagebox.showwarning("불러오기 오류", message)

    # 통계
    def show_statistics(self):
        s = self.manager.get_statistics()

        if s is None:
            messagebox.showinfo("통계", "등록된 정보가 없습니다.")
            return

        text = "전체 인원수: " + str(s["count"]) + "명"
        text += " (남 " + str(s["male_count"]) + "명, 여 " + str(s["female_count"]) + "명)\n"
        text += "평균 나이: " + str(s["avg_age"]) + "세\n"
        text += "평균 키: " + str(s["avg_height"]) + "cm\n"
        text += "평균 몸무게: " + str(s["avg_weight"]) + "kg\n"
        text += "평균 BMI: " + str(s["avg_bmi"]) + "\n"
        text += "키 표준편차: " + str(s["height_sd"]) + "\n"
        text += "몸무게 표준편차: " + str(s["weight_sd"]) + "\n"
        text += "BMI 표준편차: " + str(s["bmi_sd"])

        messagebox.showinfo("통계", text)