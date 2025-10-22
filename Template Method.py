import logging
from abc import ABC, abstractmethod

logging.basicConfig(level=logging.INFO, format='%(asctime)s - [%(levelname)s] - %(message)s')


class ReportGenerator(ABC):
    def generate_report(self, data: dict):
        logging.info(f"Начало генерации отчета типа '{self.__class__.__name__}'.")
        self.collect_data(data)
        self.format_data()
        if self.needs_header():
            self.generate_header()
        self.generate_body()
        self.generate_footer()

        if self.customer_wants_to_save():
            self.save_file()
        else:
            self.send_by_email()
        logging.info("Генерация отчета завершена.")

    def collect_data(self, data: dict):
        self._data = data
        logging.info("Данные собраны.")

    @abstractmethod
    def format_data(self):
        pass

    @abstractmethod
    def generate_header(self):
        pass

    @abstractmethod
    def generate_body(self):
        pass

    @abstractmethod
    def generate_footer(self):
        pass

    @abstractmethod
    def save_file(self):
        pass

    def needs_header(self) -> bool:
        return True

    def customer_wants_to_save(self) -> bool:
        return True

    def send_by_email(self):
        logging.info(f"Отчет '{self._data.get('title')}' отправлен по электронной почте.")


class PdfReport(ReportGenerator):
    def format_data(self): logging.info("Данные отформатированы для PDF.")

    def generate_header(self): logging.info("PDF Header: Сгенерирован заголовок.")

    def generate_body(self): logging.info(f"PDF Body: {self._data}")

    def generate_footer(self): logging.info("PDF Footer: Сгенерирована последняя страница.")

    def save_file(self): logging.info("Отчет сохранен в формате PDF.")


class ExcelReport(ReportGenerator):
    def format_data(self):
        logging.info("Данные структурированы для Excel листов.")

    def generate_header(self):
        logging.info("Excel Header: Созданы названия колонок.")

    def generate_body(self):
        logging.info(f"Excel Body: Данные {self._data} внесены в ячейки.")

    def generate_footer(self):
        logging.info("Excel Footer: Добавлен итоговый лист.")

    def save_file(self):
        logging.info("Отчет сохранен в формате XLSX.")

    def customer_wants_to_save(self) -> bool:
        while True:
            answer = input("Сохранить отчет Excel на диск? (yes/no): ").lower()
            if answer in ["yes", "y"]: return True
            if answer in ["no", "n"]: return False
            print("Некорректный ввод. Пожалуйста, введите 'yes' или 'no'.")


class CsvReport(ReportGenerator):
    def format_data(self): logging.info("Данные будут сохранены как значения, разделенные запятыми.")

    def generate_header(self): logging.info("CSV Header: Первая строка будет содержать заголовки.")

    def generate_body(self): logging.info(f"CSV Body: Данные {self._data} преобразованы в строки.")

    def generate_footer(self): pass

    def save_file(self): logging.info("Отчет сохранен в формате CSV.")

    def needs_header(self) -> bool:
        return self._data.get('include_header', True)


if __name__ == "__main__":
    sample_data = {'title': 'Ежемесячный отчет', 'content': '...'}

    print("\n--- Генерация PDF отчета ---")
    pdf_generator = PdfReport()
    pdf_generator.generate_report(sample_data)

    print("\n--- Генерация Excel отчета (с запросом пользователя) ---")
    excel_generator = ExcelReport()
    excel_generator.generate_report(sample_data)

    print("\n--- Генерация CSV отчета ---")
    csv_generator = CsvReport()
    csv_generator.generate_report(sample_data)