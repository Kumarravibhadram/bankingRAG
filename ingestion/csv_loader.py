# This module handles loading CSV files for ingestion.
import csv

class CSVLoader:

    @staticmethod
    def load_csv(file_path):
        with open(file_path, newline='', encoding='utf-8') as csvfile:
            reader = csv.reader(csvfile)
            data = [row for row in reader]
        return data
