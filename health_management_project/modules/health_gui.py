
import tkinter as tk
from tkinter import ttk, messagebox
import os
import json
import csv
import pickle

from modules.health_logic import HealthManager
from modules.health_db import HealthRecord


class HealthManagerGUI:

    def __init__(self, root):
        self.root = root
        self.root.title("BMI 건강정보 관리 시스템")
        self.root.geometry("1000x700")

        # 건강정보 관리 객체
        self.manager = HealthManager()

        # 선택한 사람의 식별번호
        self.selected_id = None

        # 데이터 저장 폴더
        self.data_folder = os.path.join(
            os.path.dirname(os.path.dirname(__file__)), "data"
        )
        os.makedirs(self.data_folder, exist_ok=True)

        self.create_widgets()
        self.show_records()

    # 화면 구성
    def create_widgets(self):

        title = tk.Label(
            self.root,
            text="BMI 건강정보 관리 시스템",
            font=("맑은 고딕", 20, "bold")
        )
        title.pack(pady=15)

        # 건강정보 입력 화면
        input_frame = tk.LabelFrame(
            self.root,
            text="건강정보 입력",
            padx=10,
            pady=10
        )
        input_frame.pack(fill="x", padx=20, pady=5)

        tk.Label(input_frame, text="이름").grid(row=0, column=0, padx=5, pady=5)
        self.name_entry = tk.Entry(input_frame)
        self.name_entry.grid(row=0, column=1, padx=5)

        tk.Label(input_frame, text="출생년도").grid(row=0, column=2, padx=5)
        self.birth_entry = tk.Entry(input_frame)
        self.birth_entry.grid(row=0, column=3, padx=5)

        tk.Label(input_frame, text="성별").grid(row=0, column=4, padx=5)
        self.gender_combo = ttk.Combobox(
            input_frame,
            values=["남", "여"],
            width=10,
            state="readonly"
        )
        self.gender_combo.grid(row=0, column=5, padx=5)

        tk.Label(input_frame, text="키(cm)").grid(row=1, column=0, padx=5, pady=5)
        self.height_entry = tk.Entry(input_frame)
        self.height_entry.grid(row=1, column=1, padx=5)

        tk.Label(input_frame, text="몸무게(kg)").grid(row=1, column=2, padx=5)
        self.weight_entry = tk.Entry(input_frame)
        self.weight_entry.grid(row=1, column=3, padx=5)

        # 기능 버튼
        button_frame = tk.Frame(self.root)
        button_frame.pack(pady=10)

        tk.Button(
            button_frame, text="정보 등록",
            width=12, command=self.add_record
        ).grid(row=0, column=0, padx=5)

        tk.Button(
            button_frame, text="정보 수정",
            width=12, command=self.update_record
        ).grid(row=0, column=1, padx=5)

        tk.Button(
            button_frame, text="정보 삭제",
            width=12, command=self.delete_record
        ).grid(row=0, column=2, padx=5)

        tk.Button(
            button_frame, text="입력 초기화",
            width=12, command=self.clear_entries
        ).grid(row=0, column=3, padx=5)

        # 검색 화면
        search_frame = tk.LabelFrame(
            self.root,
            text="건강정보 검색",
            padx=10,
            pady=10
        )
        search_frame.pack(fill="x", padx=20, pady=5)

        self.search_entry = tk.Entry(search_frame, width=25)
        self.search_entry.pack(side="left", padx=5)

        tk.Button(
            search_frame, text="검색",
            command=self.search_record
        ).pack(side="left", padx=5)

        tk.Button(
            search_frame, text="전체 목록",
            command=self.show_records
        ).pack(side="left", padx=5)

        # 건강정보 목록
        list_frame = tk.LabelFrame(
            self.root,
            text="건강정보 목록",
            padx=10,
            pady=10
        )
        list_frame.pack(fill="both", expand=True, padx=20, pady=5)

        columns = (
            "id", "name", "birth_year", "gender",
            "height", "weight", "bmi", "status"
        )

        self.tree = ttk.Treeview(
            list_frame,
            columns=columns,
            show="headings",
            height=12
        )

        headings = {
            "id": "식별번호",
            "name": "이름",
            "birth_year": "출생년도",
            "gender": "성별",
            "height": "키",
            "weight": "몸무게",
            "bmi": "BMI",
            "status": "비만도"
        }

        for column, heading in headings.items():
            self.tree.heading(column, text=heading)
            self.tree.column(column, width=100, anchor="center")

        scrollbar = ttk.Scrollbar(
            list_frame,
            orient="vertical",
            command=self.tree.yview
        )

        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # 목록에서 항목을 선택하면 입력창에 표시
        self.tree.bind("<<TreeviewSelect>>", self.select_record)

        # 파일 저장 및 불러오기
        file_frame = tk.LabelFrame(
            self.root,
            text="파일 저장 및 불러오기",
            padx=10,
            pady=10
        )
        file_frame.pack(fill="x", padx=20, pady=5)

        tk.Label(file_frame, text="파일 형식").pack(side="left", padx=5)

        self.file_combo = ttk.Combobox(
            file_frame,
            values=["json", "csv", "txt", "pkl"],
            width=10,
            state="readonly"
        )
        self.file_combo.set("json")
        self.file_combo.pack(side="left", padx=5)

        tk.Button(
            file_frame, text="파일 저장",
            command=self.save_data
        ).pack(side="left", padx=10)

        tk.Button(
            file_frame, text="파일 불러오기",
            command=self.load_data
        ).pack(side="left", padx=5)

        tk.Button(
            file_frame, text="통계 보기",
            command=self.show_statistics
        ).pack(side="left", padx=10)

    # 입력창 데이터 가져오기
    def get_input_data(self):

        name = self.name_entry.get().strip()
        birth_year = int(self.birth_entry.get())
        gender = self.gender_combo.get()
        height = float(self.height_entry.get())
        weight = float(self.weight_entry.get())

        if name == "" or gender == "":
            raise ValueError

        if height <= 0 or weight <= 0:
            raise ValueError

        return name, birth_year, gender, height, weight

    # 건강정보 등록
    def add_record(self):

        try:
            name, birth_year, gender, height, weight = self.get_input_data()

            result = self.manager.add_record(
                name, birth_year, gender, height, weight
            )

            if result:
                messagebox.showinfo("등록 완료", "건강정보가 등록되었습니다.")
                self.show_records()
                self.clear_entries()
            else:
                messagebox.showwarning("등록 실패", "이미 등록된 사람이거나 등록에 실패했습니다.")

        except ValueError:
            messagebox.showwarning(
                "입력 오류",
                "이름, 출생년도, 성별, 키, 몸무게를 올바르게 입력해주세요."
            )

    # 전체 목록 출력
    def show_records(self):

        for item in self.tree.get_children():
            self.tree.delete(item)

        records = self.manager.get_all_records()

        for record in records:
            self.tree.insert(
                "",
                "end",
                iid=record.id,
                values=(
                    record.id,
                    record.name,
                    record.birth_year,
                    record.gender,
                    record.height,
                    record.weight,
                    record.bmi,
                    record.status
                )
            )

    # 목록에서 사람 선택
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

    # 건강정보 수정
    def update_record(self):

        if self.selected_id is None:
            messagebox.showwarning("선택 오류", "수정할 사람을 먼저 선택해주세요.")
            return

        try:
            height = float(self.height_entry.get())
            weight = float(self.weight_entry.get())

            if height <= 0 or weight <= 0:
                raise ValueError

            result = self.manager.update_record(
                self.selected_id, height, weight
            )

            if result:
                messagebox.showinfo("수정 완료", "건강정보가 수정되었습니다.")
                self.show_records()
                self.clear_entries()
            else:
                messagebox.showwarning("수정 실패", "정보를 수정할 수 없습니다.")

        except ValueError:
            messagebox.showwarning(
                "입력 오류",
                "키와 몸무게는 0보다 큰 숫자로 입력해주세요."
            )

    # 건강정보 삭제
    def delete_record(self):

        if self.selected_id is None:
            messagebox.showwarning("선택 오류", "삭제할 사람을 먼저 선택해주세요.")
            return

        result = messagebox.askyesno(
            "삭제 확인",
            "선택한 건강정보를 삭제하시겠습니까?"
        )

        if result:
            result = self.manager.delete_record(self.selected_id)

            if result:
                messagebox.showinfo("삭제 완료", "건강정보가 삭제되었습니다.")
                self.show_records()
                self.clear_entries()
            else:
                messagebox.showwarning("삭제 실패", "삭제할 정보가 없습니다.")

    # 건강정보 검색
    def search_record(self):

        keyword = self.search_entry.get().strip()

        if keyword == "":
            messagebox.showwarning("검색 오류", "이름이나 식별번호를 입력해주세요.")
            return

        for item in self.tree.get_children():
            self.tree.delete(item)

        record = self.manager.search_by_id(keyword)

        if record is not None:
            result = [record]
        else:
            result = self.manager.search_by_name(keyword)

        for record in result:
            self.tree.insert(
                "",
                "end",
                iid=record.id,
                values=(
                    record.id,
                    record.name,
                    record.birth_year,
                    record.gender,
                    record.height,
                    record.weight,
                    record.bmi,
                    record.status
                )
            )

        if len(result) == 0:
            messagebox.showinfo("검색 결과", "검색된 정보가 없습니다.")

    # 입력창 초기화
    def clear_entries(self):

        self.name_entry.delete(0, tk.END)
        self.birth_entry.delete(0, tk.END)
        self.gender_combo.set("")
        self.height_entry.delete(0, tk.END)
        self.weight_entry.delete(0, tk.END)

        self.selected_id = None

    # 통계 보기
    def show_statistics(self):

        stats = self.manager.get_statistics()

        if stats is None:
            messagebox.showinfo("통계", "등록된 건강정보가 없습니다.")
            return

        result = (
            "[건강정보 통계]\n\n"
            + "전체 인원수: " + str(stats["count"]) + "명\n"
            + "평균 키: " + str(stats["avg_height"]) + "cm\n"
            + "평균 몸무게: " + str(stats["avg_weight"]) + "kg\n"
            + "평균 BMI: " + str(stats["avg_bmi"]) + "\n\n"
            + "키 표준편차: " + str(stats["height_sd"]) + "\n"
            + "몸무게 표준편차: " + str(stats["weight_sd"]) + "\n"
            + "BMI 표준편차: " + str(stats["bmi_sd"])
        )

        messagebox.showinfo("건강정보 통계", result)

    # 파일 저장
    def save_data(self):

        file_type = self.file_combo.get()
        file_path = os.path.join(
            self.data_folder, "health_data." + file_type
        )

        records = [record.__dict__ for record in self.manager.records]

        try:
            if file_type == "json":

                with open(file_path, "w", encoding="utf-8") as file:
                    json.dump(records, file, ensure_ascii=False, indent=4)

            elif file_type == "csv":

                with open(file_path, "w", newline="", encoding="utf-8-sig") as file:
                    writer = csv.DictWriter(
                        file,
                        fieldnames=[
                            "id", "name", "birth_year", "gender",
                            "height", "weight", "bmi", "status"
                        ]
                    )
                    writer.writeheader()
                    writer.writerows(records)

            elif file_type == "txt":

                with open(file_path, "w", encoding="utf-8") as file:
                    for record in records:
                        file.write(",".join(map(str, record.values())) + "\n")

            elif file_type == "pkl":

                with open(file_path, "wb") as file:
                    pickle.dump(records, file)

            messagebox.showinfo("저장 완료", "파일 저장이 완료되었습니다.")

        except (OSError, pickle.PicklingError) as e:
            messagebox.showerror("저장 오류", str(e))

    # 파일 불러오기
    def load_data(self):

        file_type = self.file_combo.get()
        file_path = os.path.join(
            self.data_folder, "health_data." + file_type
        )

        try:
            if file_type == "json":

                with open(file_path, "r", encoding="utf-8") as file:
                    records = json.load(file)

            elif file_type == "csv":

                with open(file_path, "r", encoding="utf-8-sig") as file:
                    reader = csv.DictReader(file)
                    records = list(reader)

            elif file_type == "txt":

                records = []

                with open(file_path, "r", encoding="utf-8") as file:
                    for line in file:
                        data = line.strip().split(",")

                        records.append({
                            "id": data[0],
                            "name": data[1],
                            "birth_year": int(data[2]),
                            "gender": data[3],
                            "height": float(data[4]),
                            "weight": float(data[5]),
                            "bmi": float(data[6]),
                            "status": data[7]
                        })

            elif file_type == "pkl":

                with open(file_path, "rb") as file:
                    records = pickle.load(file)

            new_records = []

            for data in records:

                new_record = HealthRecord(
                    data["id"],
                    data["name"],
                    int(data["birth_year"]),
                    data["gender"],
                    float(data["height"]),
                    float(data["weight"]),
                    float(data["bmi"]),
                    data["status"]
                )

                new_records.append(new_record)

            self.manager.records = new_records

            self.show_records()
            self.clear_entries()

            messagebox.showinfo("불러오기 완료", "파일을 불러왔습니다.")

        except FileNotFoundError:
            messagebox.showwarning("파일 오류", "저장된 파일이 없습니다.")

        except (OSError, ValueError, KeyError, IndexError,
                json.JSONDecodeError, pickle.UnpicklingError) as e:
            messagebox.showerror("불러오기 오류", str(e))


# 프로그램 실행
if __name__ == "__main__":

    root = tk.Tk()

    app = HealthManagerGUI(root)

    root.mainloop()
