
# AI 사용 주석
# AI 종류: Claude
# AI 사용 목적: tkinter를 활용한 건강정보 관리 GUI 코드를 다른 모듈과 충돌 없이 쉽고 짧게 정리하고, 화면 구성과 파일 저장/불러오기 방법을 이해하기 위해 활용함.
# 사용한 사람: 본인
# 사용 날짜: 2026-12-02

import tkinter as tk
from tkinter import ttk, messagebox
import os
import json
import csv
import pickle

from modules.health_logic import HealthManager
from modules.health_db import HealthRecord

FIELDS = ["id", "name", "birth_year", "gender", "height", "weight", "bmi", "status"]
TITLES = ["식별번호", "이름", "출생년도", "성별", "키", "몸무게", "BMI", "비만도"]


class HealthManagerGUI:

    def __init__(self, root):
        self.root = root
        self.root.title("BMI 건강정보 관리 시스템")
        self.root.geometry("1000x700")

        self.manager = HealthManager()
        self.selected_id = None

        # 데이터 저장 폴더 (프로젝트 폴더/data)
        self.data_folder = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
        os.makedirs(self.data_folder, exist_ok=True)

        self.create_widgets()
        self.show_records()

    # 화면 만들기
    def create_widgets(self):
        tk.Label(self.root, text="BMI 건강정보 관리 시스템",
                 font=("맑은 고딕", 20, "bold")).pack(pady=15)

        # 입력칸
        box = tk.LabelFrame(self.root, text="건강정보 입력", padx=10, pady=10)
        box.pack(fill="x", padx=20, pady=5)

        tk.Label(box, text="이름").grid(row=0, column=0, padx=5, pady=5)
        self.name_entry = tk.Entry(box)
        self.name_entry.grid(row=0, column=1)

        tk.Label(box, text="출생년도").grid(row=0, column=2, padx=5)
        self.birth_entry = tk.Entry(box)
        self.birth_entry.grid(row=0, column=3)

        tk.Label(box, text="성별").grid(row=0, column=4, padx=5)
        self.gender_combo = ttk.Combobox(box, values=["남", "여"], width=10, state="readonly")
        self.gender_combo.grid(row=0, column=5)

        tk.Label(box, text="키(cm)").grid(row=1, column=0, padx=5, pady=5)
        self.height_entry = tk.Entry(box)
        self.height_entry.grid(row=1, column=1)

        tk.Label(box, text="몸무게(kg)").grid(row=1, column=2, padx=5)
        self.weight_entry = tk.Entry(box)
        self.weight_entry.grid(row=1, column=3)

        # 버튼
        box = tk.Frame(self.root)
        box.pack(pady=10)
        tk.Button(box, text="정보 등록", width=12, command=self.add_record).pack(side="left", padx=5)
        tk.Button(box, text="정보 수정", width=12, command=self.update_record).pack(side="left", padx=5)
        tk.Button(box, text="정보 삭제", width=12, command=self.delete_record).pack(side="left", padx=5)
        tk.Button(box, text="입력 초기화", width=12, command=self.clear_entries).pack(side="left", padx=5)

        # 검색
        box = tk.LabelFrame(self.root, text="건강정보 검색", padx=10, pady=10)
        box.pack(fill="x", padx=20, pady=5)
        self.search_entry = tk.Entry(box, width=25)
        self.search_entry.pack(side="left", padx=5)
        tk.Button(box, text="검색", command=self.search_record).pack(side="left", padx=5)
        tk.Button(box, text="전체 목록", command=self.show_records).pack(side="left", padx=5)

        # 목록 표
        box = tk.LabelFrame(self.root, text="건강정보 목록", padx=10, pady=10)
        box.pack(fill="both", expand=True, padx=20, pady=5)
        self.tree = ttk.Treeview(box, columns=FIELDS, show="headings", height=12)
        for i in range(len(FIELDS)):
            self.tree.heading(FIELDS[i], text=TITLES[i])
            self.tree.column(FIELDS[i], width=100, anchor="center")
        bar = ttk.Scrollbar(box, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=bar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        bar.pack(side="right", fill="y")
        self.tree.bind("<<TreeviewSelect>>", self.select_record)

        # 파일
        box = tk.LabelFrame(self.root, text="파일 저장 및 불러오기", padx=10, pady=10)
        box.pack(fill="x", padx=20, pady=5)
        tk.Label(box, text="파일 형식").pack(side="left", padx=5)
        self.file_combo = ttk.Combobox(box, values=["json", "csv", "txt", "pkl"],
                                       width=10, state="readonly")
        self.file_combo.set("json")
        self.file_combo.pack(side="left", padx=5)
        tk.Button(box, text="파일 저장", command=self.save_data).pack(side="left", padx=10)
        tk.Button(box, text="파일 불러오기", command=self.load_data).pack(side="left", padx=5)
        tk.Button(box, text="통계 보기", command=self.show_statistics).pack(side="left", padx=10)

    # 입력값 읽기 (잘못되면 ValueError)
    def get_input_data(self):
        name = self.name_entry.get().strip()
        birth_year = int(self.birth_entry.get())
        gender = self.gender_combo.get()
        height = float(self.height_entry.get())
        weight = float(self.weight_entry.get())
        if name == "" or gender == "" or height <= 0 or weight <= 0:
            raise ValueError
        return name, birth_year, gender, height, weight

    # 표에 목록 채우기
    def fill_tree(self, records):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for r in records:
            self.tree.insert("", "end", iid=r.id, values=(
                r.id, r.name, r.birth_year, r.gender, r.height, r.weight, r.bmi, r.status))

    def show_records(self):
        self.fill_tree(self.manager.get_all_records())

    # 등록
    def add_record(self):
        try:
            name, birth_year, gender, height, weight = self.get_input_data()
        except ValueError:
            messagebox.showwarning("입력 오류", "이름, 출생년도, 성별, 키, 몸무게를 올바르게 입력해주세요.")
            return

        if self.manager.add_record(name, birth_year, gender, height, weight):
            messagebox.showinfo("등록 완료", "건강정보가 등록되었습니다.")
            self.show_records()
            self.clear_entries()
        else:
            messagebox.showwarning("등록 실패", "이미 등록된 사람이거나 등록에 실패했습니다.")

    # 표에서 선택하면 입력칸에 넣기
    def select_record(self, event):
        selected = self.tree.selection()
        if not selected:
            return
        values = self.tree.item(selected[0], "values")
        self.clear_entries()
        self.selected_id = values[0]
        self.name_entry.insert(0, values[1])
        self.birth_entry.insert(0, values[2])
        self.gender_combo.set(values[3])
        self.height_entry.insert(0, values[4])
        self.weight_entry.insert(0, values[5])

    # 수정
    def update_record(self):
        if self.selected_id is None:
            messagebox.showwarning("선택 오류", "수정할 사람을 먼저 선택해주세요.")
            return
        try:
            height = float(self.height_entry.get())
            weight = float(self.weight_entry.get())
        except ValueError:
            height = 0
            weight = 0

        if self.manager.update_record(self.selected_id, height, weight):
            messagebox.showinfo("수정 완료", "건강정보가 수정되었습니다.")
            self.show_records()
            self.clear_entries()
        else:
            messagebox.showwarning("입력 오류", "키와 몸무게는 0보다 큰 숫자로 입력해주세요.")

    # 삭제
    def delete_record(self):
        if self.selected_id is None:
            messagebox.showwarning("선택 오류", "삭제할 사람을 먼저 선택해주세요.")
            return
        if not messagebox.askyesno("삭제 확인", "선택한 건강정보를 삭제하시겠습니까?"):
            return

        if self.manager.delete_record(self.selected_id):
            messagebox.showinfo("삭제 완료", "건강정보가 삭제되었습니다.")
            self.show_records()
            self.clear_entries()
        else:
            messagebox.showwarning("삭제 실패", "삭제할 정보가 없습니다.")

    # 검색 (식별번호 먼저, 없으면 이름)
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

        self.fill_tree(result)
        if len(result) == 0:
            messagebox.showinfo("검색 결과", "검색된 정보가 없습니다.")

    # 입력칸 비우기
    def clear_entries(self):
        self.name_entry.delete(0, tk.END)
        self.birth_entry.delete(0, tk.END)
        self.gender_combo.set("")
        self.height_entry.delete(0, tk.END)
        self.weight_entry.delete(0, tk.END)
        self.selected_id = None

    # 통계
    def show_statistics(self):
        s = self.manager.get_statistics()
        if s is None:
            messagebox.showinfo("통계", "등록된 건강정보가 없습니다.")
            return

        text = "[건강정보 통계]\n\n"
        text += "전체 인원수: " + str(s["count"]) + "명\n"
        text += "평균 키: " + str(s["avg_height"]) + "cm\n"
        text += "평균 몸무게: " + str(s["avg_weight"]) + "kg\n"
        text += "평균 BMI: " + str(s["avg_bmi"]) + "\n\n"
        text += "키 표준편차: " + str(s["height_sd"]) + "\n"
        text += "몸무게 표준편차: " + str(s["weight_sd"]) + "\n"
        text += "BMI 표준편차: " + str(s["bmi_sd"])
        messagebox.showinfo("건강정보 통계", text)

    # 파일 경로
    def get_file_path(self):
        return os.path.join(self.data_folder, "health_data." + self.file_combo.get())

    # 파일 저장
    def save_data(self):
        file_type = self.file_combo.get()
        path = self.get_file_path()

        records = []
        for r in self.manager.records:
            records.append(r.to_dict())

        try:
            if file_type == "json":
                with open(path, "w", encoding="utf-8") as f:
                    json.dump(records, f, ensure_ascii=False, indent=4)
            elif file_type == "csv":
                with open(path, "w", newline="", encoding="utf-8-sig") as f:
                    writer = csv.DictWriter(f, fieldnames=FIELDS)
                    writer.writeheader()
                    writer.writerows(records)
            elif file_type == "txt":
                with open(path, "w", encoding="utf-8") as f:
                    for d in records:
                        line = []
                        for key in FIELDS:
                            line.append(str(d[key]))
                        f.write(",".join(line) + "\n")
            elif file_type == "pkl":
                with open(path, "wb") as f:
                    pickle.dump(records, f)
            messagebox.showinfo("저장 완료", "파일 저장이 완료되었습니다.")
        except (OSError, pickle.PicklingError) as e:
            messagebox.showerror("저장 오류", str(e))

    # 파일 불러오기
    def load_data(self):
        file_type = self.file_combo.get()
        path = self.get_file_path()

        try:
            records = []
            if file_type == "json":
                with open(path, "r", encoding="utf-8") as f:
                    records = json.load(f)
            elif file_type == "csv":
                with open(path, "r", encoding="utf-8-sig") as f:
                    records = list(csv.DictReader(f))
            elif file_type == "txt":
                with open(path, "r", encoding="utf-8") as f:
                    for line in f:
                        if line.strip() != "":
                            records.append(dict(zip(FIELDS, line.strip().split(","))))
            elif file_type == "pkl":
                with open(path, "rb") as f:
                    records = pickle.load(f)

            new_records = []
            for d in records:
                new_records.append(HealthRecord(
                    d["id"], d["name"], int(d["birth_year"]), d["gender"],
                    float(d["height"]), float(d["weight"]), float(d["bmi"]), d["status"]))

            self.manager.records = new_records
            self.show_records()
            self.clear_entries()
            messagebox.showinfo("불러오기 완료", "파일을 불러왔습니다.")

        except FileNotFoundError:
            messagebox.showwarning("파일 오류", "저장된 파일이 없습니다.")
        except (OSError, ValueError, KeyError, IndexError,
                json.JSONDecodeError, pickle.UnpicklingError) as e:
            messagebox.showerror("불러오기 오류", str(e))


if __name__ == "__main__":
    root = tk.Tk()
    app = HealthManagerGUI(root)
    root.mainloop()
