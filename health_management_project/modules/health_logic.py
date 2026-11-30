# AI 사용 주석
# AI 종류: ChatGPT (2026-11-23 최초 작성), 
# AI 사용 목적: 객체지향 프로그래밍을 활용한 건강정보 관리 기능(CRUD, BMI, 통계) 구현 
# 사용한 사람: 윤완
# 사용 날짜: 2026-11-23, 2026-11-30

from datetime import datetime
from modules.health_db import HealthRecord, save_records, load_records


class HealthManager:
    """건강정보를 관리하는 클래스 (등록, 조회, 검색, 수정, 삭제, 통계, 파일 저장)"""

    def __init__(self, records=None):
        """인자: records - 처음에 가지고 있을 HealthRecord 목록 (없으면 빈 목록)"""
        if records is None:
            records = []
        self.records = records

    def calculate_bmi(self, height, weight):
        """BMI를 계산한다. 인자: height - 키(cm), weight - 몸무게(kg)"""
        meter = height / 100
        return round(weight / (meter * meter), 2)

    def calculate_status(self, bmi):
        """BMI로 비만도(저체중, 정상, 과체중, 비만)를 판정한다. 인자: bmi - BMI 수치"""
        if bmi < 18.5:
            return "저체중"
        elif bmi < 23:
            return "정상"
        elif bmi < 25:
            return "과체중"
        else:
            return "비만"

    def check_input(self, name, birth_year, gender, height, weight):
        """입력값이 올바르면 True. (이름/성별 필수, 출생년도 1900~올해, 키 50~300, 몸무게 10~500)"""
        if name == "" or gender == "":
            return False
        if birth_year < 1900 or birth_year > datetime.now().year:
            return False
        if height < 50 or height > 300:
            return False
        if weight < 10 or weight > 500:
            return False
        return True

    def is_duplicate(self, name, birth_year, except_record=None):
        """이름과 출생년도가 같은 사람이 있으면 True. 인자: except_record - 검사에서 뺄 사람(수정할 때 본인)"""
        for record in self.records:
            if record is not except_record and record.name == name and record.birth_year == birth_year:
                return True
        return False

    def generate_id(self):
        """P연도-번호 형식(예: P2026-0001)의 식별번호를 만든다. 이미 있는 번호와는 겹치지 않는다."""
        year = datetime.now().year
        number = len(self.records) + 1
        while self.search_by_id(f"P{year}-{number:04d}") is not None:
            number = number + 1
        return f"P{year}-{number:04d}"

    def add_record(self, name, birth_year, gender, height, weight):
        """
        새 건강정보를 등록한다. 성공하면 True, 입력이 잘못됐거나 이미 등록된 사람이면 False
        인자: name - 이름, birth_year - 출생년도, gender - 성별, height - 키, weight - 몸무게
        """
        if not self.check_input(name, birth_year, gender, height, weight):
            return False
        if self.is_duplicate(name, birth_year):
            return False

        bmi = self.calculate_bmi(height, weight)
        status = self.calculate_status(bmi)
        self.records.append(HealthRecord(
            self.generate_id(), name, birth_year, gender, height, weight, bmi, status))
        return True

    def get_all_records(self):
        """등록된 건강정보 전체 목록을 반환한다."""
        return self.records

    def search_by_id(self, patient_id):
        """식별번호가 같은 건강정보를 찾는다. 없으면 None. 인자: patient_id - 식별번호"""
        for record in self.records:
            if record.id == patient_id:
                return record
        return None

    def search_by_name(self, name):
        """이름에 입력한 글자가 들어 있는 건강정보 목록을 반환한다. 인자: name - 검색할 이름(일부만 가능)"""
        result = []
        for record in self.records:
            if name in record.name:
                result.append(record)
        return result

    def update_record(self, patient_id, height, weight, name=None, birth_year=None, gender=None):
        """
        건강정보를 수정하고 BMI와 비만도를 다시 계산한다. 성공하면 True, 실패하면 False
        인자: patient_id - 식별번호, height - 키, weight - 몸무게,
              name/birth_year/gender - 입력하지 않으면 원래 값을 그대로 사용
        """
        record = self.search_by_id(patient_id)
        if record is None:
            return False

        if name is None:
            name = record.name
        if birth_year is None:
            birth_year = record.birth_year
        if gender is None:
            gender = record.gender

        if not self.check_input(name, birth_year, gender, height, weight):
            return False
        if self.is_duplicate(name, birth_year, record):
            return False

        record.name = name
        record.birth_year = birth_year
        record.gender = gender
        record.height = height
        record.weight = weight
        record.bmi = self.calculate_bmi(height, weight)
        record.status = self.calculate_status(record.bmi)
        return True

    def delete_record(self, patient_id):
        """식별번호로 건강정보를 삭제한다. 성공하면 True, 없으면 False. 인자: patient_id - 식별번호"""
        record = self.search_by_id(patient_id)
        if record is None:
            return False

        self.records.remove(record)
        return True

    def save_data(self, file_type):
        """파일(json, csv, txt, pkl)로 저장한다. (성공 여부, 안내 메시지)를 반환. 인자: file_type - 파일 형식"""
        try:
            save_records(self.records, file_type)
            return True, "파일 저장이 완료되었습니다."
        except Exception as e:
            return False, "파일 저장 중 오류가 발생했습니다: " + str(e)

    def load_data(self, file_type):
        """파일에서 불러온다. (성공 여부, 안내 메시지)를 반환하고, 실패하면 원래 목록은 그대로 둔다."""
        try:
            records = load_records(file_type)
        except FileNotFoundError:
            return False, "저장된 파일이 없습니다."
        except Exception as e:
            return False, "파일을 읽는 중 오류가 발생했습니다: " + str(e)

        self.records = records
        return True, "파일 불러오기가 완료되었습니다."

    def average(self, numbers):
        """숫자 목록의 평균을 구한다."""
        return sum(numbers) / len(numbers)

    def standard_deviation(self, numbers):
        """숫자 목록의 표준편차를 구한다. (모집단 기준)"""
        avg = self.average(numbers)
        total = 0
        for number in numbers:
            total = total + (number - avg) ** 2
        return (total / len(numbers)) ** 0.5

    def get_statistics(self):
        """인원수, 성별 인원수, 평균 나이, 키/몸무게/BMI의 평균과 표준편차를 딕셔너리로 반환한다. (없으면 None)"""
        if len(self.records) == 0:
            return None

        heights = []
        weights = []
        bmis = []
        ages = []
        male_count = 0

        for record in self.records:
            heights.append(record.height)
            weights.append(record.weight)
            bmis.append(record.bmi)
            ages.append(datetime.now().year - record.birth_year)
            if record.gender == "남":
                male_count = male_count + 1

        return {
            "count": len(self.records),
            "male_count": male_count,
            "female_count": len(self.records) - male_count,
            "avg_age": round(self.average(ages), 1),
            "avg_height": round(self.average(heights), 2),
            "avg_weight": round(self.average(weights), 2),
            "avg_bmi": round(self.average(bmis), 2),
            "height_sd": round(self.standard_deviation(heights), 2),
            "weight_sd": round(self.standard_deviation(weights), 2),
            "bmi_sd": round(self.standard_deviation(bmis), 2)
        }


def print_record(record):
    """건강정보 한 명을 콘솔에 출력한다."""
    print(record.id, record.name, record.birth_year, record.gender,
          record.height, record.weight, record.bmi, record.status)


def main():
    """콘솔에서 HealthManager의 기능을 테스트하는 프로그램"""
    manager = HealthManager()

    while True:
        print("\n1.추가 2.목록 3.검색 4.수정 5.삭제 6.통계 7.저장 8.불러오기 0.종료")
        choice = input("메뉴를 선택하세요: ")

        if choice == "1":
            try:
                name = input("이름: ")
                birth_year = int(input("출생년도: "))
                gender = input("성별(남/여): ")
                height = float(input("키(cm): "))
                weight = float(input("몸무게(kg): "))
            except ValueError:
                print("숫자를 올바르게 입력해주세요.")
                continue

            if manager.add_record(name, birth_year, gender, height, weight):
                print("추가되었습니다.")
            else:
                print("추가 실패: 입력 범위를 확인하거나 이미 등록된 사람입니다.")

        elif choice == "2":
            if len(manager.get_all_records()) == 0:
                print("등록된 건강정보가 없습니다.")
            for record in manager.get_all_records():
                print_record(record)

        elif choice == "3":
            keyword = input("식별번호 또는 이름: ")
            record = manager.search_by_id(keyword)
            if record is not None:
                result = [record]
            else:
                result = manager.search_by_name(keyword)

            if len(result) == 0:
                print("해당 정보가 없습니다.")
            for record in result:
                print_record(record)

        elif choice == "4":
            patient_id = input("수정할 식별번호: ")
            try:
                height = float(input("변경할 키(cm): "))
                weight = float(input("변경할 몸무게(kg): "))
            except ValueError:
                print("숫자를 올바르게 입력해주세요.")
                continue

            if manager.update_record(patient_id, height, weight):
                print("수정되었습니다.")
            else:
                print("수정 실패: 식별번호나 입력 범위를 확인해주세요.")

        elif choice == "5":
            if manager.delete_record(input("삭제할 식별번호: ")):
                print("삭제되었습니다.")
            else:
                print("해당 정보가 없습니다.")

        elif choice == "6":
            stats = manager.get_statistics()
            if stats is None:
                print("통계를 계산할 데이터가 없습니다.")
            else:
                for key, value in stats.items():
                    print(key, ":", value)

        elif choice == "7":
            print(manager.save_data(input("파일 형식(json/csv/txt/pkl): "))[1])

        elif choice == "8":
            print(manager.load_data(input("파일 형식(json/csv/txt/pkl): "))[1])

        elif choice == "0":
            print("프로그램을 종료합니다.")
            break

        else:
            print("잘못된 메뉴입니다. 다시 선택해주세요.")


if __name__ == "__main__":
    main()