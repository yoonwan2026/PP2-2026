# AI 사용 주석
# AI 종류: ChatGPT
# 사용 목적: 건강정보 관리 모듈의 기본 코드 작성 및 이해
# 사용한 사람: 윤완
# 사용 날짜: 2026-11-15
# 추가 수정: Claude (파일 저장/불러오기 함수 정리, 2026-11-30)

import os
import json
import csv
import pickle

# 프로젝트 폴더 안의 data 폴더 (어디서 실행해도 같은 위치를 사용한다)
DATA_FOLDER = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data"
)

# 저장할 항목 이름
FIELDS = ["id", "name", "birth_year", "gender", "height", "weight", "bmi", "status"]


# 1. 건강정보 한 명의 데이터를 저장하는 클래스
class HealthRecord:

    def __init__(self, id, name, birth_year, gender, height, weight, bmi, status):
        self.id = id
        self.name = name
        self.birth_year = birth_year
        self.gender = gender
        self.height = height
        self.weight = weight
        self.bmi = bmi
        self.status = status

    # 객체를 딕셔너리로 바꾸는 함수
    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "birth_year": self.birth_year,
            "gender": self.gender,
            "height": self.height,
            "weight": self.weight,
            "bmi": self.bmi,
            "status": self.status
        }


# 2. 파일 경로 만들기
def get_file_path(file_type):
    # data 폴더가 없으면 자동으로 만들기
    os.makedirs(DATA_FOLDER, exist_ok=True)
    return os.path.join(DATA_FOLDER, "health_data." + file_type)


# 3. 딕셔너리를 HealthRecord 객체로 바꾸기
def dict_to_record(data):
    return HealthRecord(
        data["id"],
        data["name"],
        int(data["birth_year"]),
        data["gender"],
        float(data["height"]),
        float(data["weight"]),
        float(data["bmi"]),
        data["status"]
    )


# 4. 파일 저장하기 (오류가 나면 예외가 발생한다)
def save_records(records, file_type):

    file_path = get_file_path(file_type)

    data = []
    for record in records:
        data.append(record.to_dict())

    # JSON 저장
    if file_type == "json":
        with open(file_path, "w", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=False, indent=4)

    # CSV 저장
    elif file_type == "csv":
        with open(file_path, "w", newline="", encoding="utf-8-sig") as file:
            writer = csv.DictWriter(file, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(data)

    # TXT 저장
    elif file_type == "txt":
        with open(file_path, "w", encoding="utf-8") as file:
            for item in data:
                file.write(",".join(map(str, item.values())) + "\n")

    # Pickle 저장
    elif file_type == "pkl":
        with open(file_path, "wb") as file:
            pickle.dump(data, file)

    else:
        raise ValueError("지원하지 않는 파일 형식입니다.")


# 5. 파일 불러오기 (HealthRecord 목록을 돌려준다, 오류가 나면 예외가 발생한다)
def load_records(file_type):

    file_path = get_file_path(file_type)

    data = []

    # JSON 불러오기
    if file_type == "json":
        with open(file_path, "r", encoding="utf-8") as file:
            data = json.load(file)

    # CSV 불러오기
    elif file_type == "csv":
        with open(file_path, "r", encoding="utf-8-sig") as file:
            reader = csv.DictReader(file)
            data = list(reader)

    # TXT 불러오기
    elif file_type == "txt":
        with open(file_path, "r", encoding="utf-8") as file:
            for line in file:
                line = line.strip()

                if line == "":
                    continue

                items = line.split(",")

                data.append({
                    "id": items[0],
                    "name": items[1],
                    "birth_year": items[2],
                    "gender": items[3],
                    "height": items[4],
                    "weight": items[5],
                    "bmi": items[6],
                    "status": items[7]
                })

    # Pickle 불러오기
    elif file_type == "pkl":
        with open(file_path, "rb") as file:
            data = pickle.load(file)

    else:
        raise ValueError("지원하지 않는 파일 형식입니다.")

    records = []
    for item in data:
        records.append(dict_to_record(item))

    return records


# 직접 실행하면 4가지 파일 형식 저장/불러오기를 검사한다
if __name__ == "__main__":

    import tempfile

    # 진짜 data 폴더의 파일이 지워지지 않도록 임시 폴더를 사용한다
    DATA_FOLDER = tempfile.mkdtemp()

    original = [
        HealthRecord("P2026-0001", "홍길동", 1995, "남", 175.0, 72.5, 23.67, "과체중"),
        HealthRecord("P2026-0002", "김영희", 1998, "여", 162.0, 52.0, 19.81, "정상")
    ]

    original_dicts = [r.to_dict() for r in original]

    for file_type in ["json", "csv", "txt", "pkl"]:

        save_records(original, file_type)
        loaded = load_records(file_type)

        loaded_dicts = [r.to_dict() for r in loaded]

        if original_dicts == loaded_dicts:
            print(file_type, "검증 성공: 원래 데이터와 일치합니다.")
        else:
            print(file_type, "검증 실패: 원래 데이터와 다릅니다.")