
# AI 사용 주석
# AI 종류: ChatGPT
# AI 사용 목적: 객체지향 프로그래밍을 활용한 건강정보 관리 기능 구현 및 모듈 간 연동 방법을 이해하고, 프로그램의 완성도를 높이기 위해 활용함.
# 사용한 사람: 본인
# 사용 날짜: 2026-11-23


from modules.health_db import HealthRecord
from datetime import datetime


# 평균과 표준편차 구하기
def get_avg_sd(numbers):
    avg = sum(numbers) / len(numbers)
    total = 0
    for x in numbers:
        total = total + (x - avg) ** 2
    sd = (total / len(numbers)) ** 0.5
    return round(avg, 2), round(sd, 2)


class HealthManager:

    def __init__(self, records=None):
        if records is None:
            records = []
        self.records = records

    # BMI 계산 (키는 cm)
    def calculate_bmi(self, height, weight):
        m = height / 100
        return round(weight / (m * m), 2)

    # 비만도 판정
    def calculate_status(self, bmi):
        if bmi < 18.5:
            return "저체중"
        elif bmi < 23:
            return "정상"
        elif bmi < 25:
            return "과체중"
        else:
            return "비만"

    # 식별번호 만들기 (겹치면 번호를 올림)
    def generate_id(self):
        number = len(self.records) + 1
        while True:
            new_id = "P" + str(datetime.now().year) + "-" + str(number).zfill(4)
            if self.search_by_id(new_id) is None:
                return new_id
            number = number + 1

    # 건강정보 추가
    def add_record(self, name, birth_year, gender, height, weight):
        if height <= 0 or weight <= 0:
            return False

        for r in self.records:
            if r.name == name and r.birth_year == birth_year:
                print("이미 등록된 사람입니다.")
                return False

        bmi = self.calculate_bmi(height, weight)
        status = self.calculate_status(bmi)
        record = HealthRecord(self.generate_id(), name, birth_year, gender,
                              height, weight, bmi, status)
        self.records.append(record)
        return True

    # 전체 목록
    def get_all_records(self):
        return self.records

    # 식별번호로 검색
    def search_by_id(self, patient_id):
        for r in self.records:
            if r.id == patient_id:
                return r
        return None

    # 이름으로 검색
    def search_by_name(self, name):
        result = []
        for r in self.records:
            if r.name == name:
                result.append(r)
        return result

    # 키, 몸무게 수정 (BMI, 비만도도 다시 계산)
    def update_record(self, patient_id, height, weight):
        r = self.search_by_id(patient_id)
        if r is None or height <= 0 or weight <= 0:
            return False

        r.height = height
        r.weight = weight
        r.bmi = self.calculate_bmi(height, weight)
        r.status = self.calculate_status(r.bmi)
        return True

    # 삭제
    def delete_record(self, patient_id):
        r = self.search_by_id(patient_id)
        if r is None:
            return False
        self.records.remove(r)
        return True

    # 통계 (평균, 표준편차)
    def get_statistics(self):
        if len(self.records) == 0:
            return None

        heights = []
        weights = []
        bmis = []
        for r in self.records:
            heights.append(r.height)
            weights.append(r.weight)
            bmis.append(r.bmi)

        avg_height, height_sd = get_avg_sd(heights)
        avg_weight, weight_sd = get_avg_sd(weights)
        avg_bmi, bmi_sd = get_avg_sd(bmis)

        return {
            "count": len(self.records),
            "avg_height": avg_height,
            "avg_weight": avg_weight,
            "avg_bmi": avg_bmi,
            "height_sd": height_sd,
            "weight_sd": weight_sd,
            "bmi_sd": bmi_sd
        }


# 한 사람 정보 출력
def print_record(r):
    print("--------------------------------")
    print("식별번호:", r.id, "/ 이름:", r.name, "/ 생년:", r.birth_year, "/ 성별:", r.gender)
    print("키:", r.height, "/ 몸무게:", r.weight, "/ BMI:", r.bmi, "/ 비만도:", r.status)


# 콘솔 프로그램
def main():
    manager = HealthManager()

    while True:
        print("\n-------- 건강정보 관리 시스템 --------")
        print("1. 추가  2. 목록  3. 검색  4. 수정  5. 삭제  6. 통계  0. 종료")
        choice = input("메뉴를 선택하세요: ")

        try:
            if choice == "1":
                name = input("이름: ")
                birth_year = int(input("출생년도: "))
                gender = input("성별: ")
                height = float(input("키(cm): "))
                weight = float(input("몸무게(kg): "))
                if manager.add_record(name, birth_year, gender, height, weight):
                    print("건강정보가 추가되었습니다.")
                else:
                    print("추가 실패 (중복이거나 키/몸무게가 0 이하입니다.)")

            elif choice == "2":
                if len(manager.records) == 0:
                    print("등록된 건강정보가 없습니다.")
                for r in manager.records:
                    print_record(r)

            elif choice == "3":
                r = manager.search_by_id(input("검색할 식별번호: "))
                if r is None:
                    print("해당 정보가 없습니다.")
                else:
                    print_record(r)

            elif choice == "4":
                patient_id = input("수정할 식별번호: ")
                height = float(input("변경할 키(cm): "))
                weight = float(input("변경할 몸무게(kg): "))
                if manager.update_record(patient_id, height, weight):
                    print("건강정보가 수정되었습니다.")
                else:
                    print("해당 정보가 없거나 수정에 실패했습니다.")

            elif choice == "5":
                if manager.delete_record(input("삭제할 식별번호: ")):
                    print("건강정보가 삭제되었습니다.")
                else:
                    print("해당 정보가 없습니다.")

            elif choice == "6":
                stats = manager.get_statistics()
                if stats is None:
                    print("통계를 계산할 데이터가 없습니다.")
                else:
                    print("전체 인원수:", stats["count"])
                    print("평균 키:", stats["avg_height"], "/ 표준편차:", stats["height_sd"])
                    print("평균 몸무게:", stats["avg_weight"], "/ 표준편차:", stats["weight_sd"])
                    print("평균 BMI:", stats["avg_bmi"], "/ 표준편차:", stats["bmi_sd"])

            elif choice == "0":
                print("프로그램을 종료합니다.")
                break

            else:
                print("잘못된 메뉴입니다. 다시 선택해주세요.")

        except ValueError:
            print("숫자를 올바르게 입력해주세요.")


if __name__ == "__main__":
    main()
