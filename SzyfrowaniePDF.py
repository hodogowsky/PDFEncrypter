import sys
import os

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QLabel, QPushButton, QLineEdit, QComboBox,
    QFileDialog, QCheckBox, QMessageBox, QVBoxLayout, QHBoxLayout,
    QWidget, QTableWidget, QTableWidgetItem
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap, QFont

# --- PDF ---
from PyPDF2 import PdfReader, PdfWriter

# === Tłumaczenia ===
TRANSLATIONS = {
    "en": {
        "title": "Encrypt / Decrypt PDF",
        "lang_label": "Language:",
        "lang_pl": "Polski (PL)",
        "lang_en": "English (EN)",
        "info_text": "This program will encrypt or decrypt your PDFs.\nThe recipient of the file will be able to open it with any PDF software\n(e.g., Google Chrome, Edge, Firefox, Adobe Reader).\n\n1. Select PDF files and enter a password.\n2. Check the box if you want to DECRYPT instead of encrypt.\n3. Files that are not PDFs will be skipped.",
        "browse_btn": "Select files...",
        "decrypt_checkbox_text": "DECRYPT (instead of encrypt)",
        "table_header_name": "File name",
        "table_header_path": "Path",
        "password_label": "Password:",
        "process_btn_encrypted": "Encrypt",
        "process_btn_decrypted": "Decrypt",
        "error_no_files_selected": "No files selected!",
        "password_min_chars_error": "Password must be at least 6 characters long.",
        "save_dir_title": "Select directory to save files",
        "success_message": "Operation completed successfully!",
        "pdf_not_encrypted_info": "The file is not encrypted. Copying without changes.",
        "password_prompt_decryption": "Enter password for the PDF file:",
        "wrong_password_error": "Incorrect password! Please try again.",
        "decryption_cancelled_error": "Decryption operation cancelled by user.",
        "error_decrypt_file": "Could not process file {file}.\n{error}",
        "author_bar": "Author: Bartłomiej Hodio - \nDepartment of Digital Forensics, Central Bureau for Combating Cybercrime in Radom",
        "version_bar": "Version 1.3 | 2025"
    },
    "pl": {
        "title": "Szyfrowanie / Deszyfrowanie PDF",
        "lang_label": "Język:",
        "lang_pl": "Polski (PL)",
        "lang_en": "English (EN)",
        "info_text": "Tym programem zaszyfrujesz lub odszyfrujesz swojego PDFa.\nOdbiorca pliku będzie mógł otworzyć go za pomocą dowolnego oprogramowania do PDF\n(np. Przeglądarki Google Chrome, Edge, Firefox, Adobe Reader).\n\n1. Wybierz pliki PDF i wprowadź hasło.\n2. Zaznacz opcję, jeśli chcesz DESZYFROWAĆ, zamiast szyfrować.\n3. Pliki inne niż PDF zostaną pominięte.",
        "browse_btn": "Wybierz pliki...",
        "decrypt_checkbox_text": "DESZYFRUJ (zamiast szyfrować)",
        "table_header_name": "Nazwa pliku",
        "table_header_path": "Ścieżka",
        "password_label": "Hasło:",
        "process_btn_encrypted": "Szyfruj",
        "process_btn_decrypted": "Deszyfruj",
        "error_no_files_selected": "Nie wybrano żadnych plików!",
        "password_min_chars_error": "Hasło musi mieć przynajmniej 6 znaków.",
        "save_dir_title": "Wybierz katalog do zapisu plików",
        "success_message": "Operacja zakończona powodzeniem!",
        "pdf_not_encrypted_info": "Plik nie jest zaszyfrowany - kopiujemy bez zmian.",
        "password_prompt_decryption": "Wpisz hasło do pliku PDF:",
        "wrong_password_error": "Nieprawidłowe hasło! Spróbuj ponownie.",
        "decryption_cancelled_error": "Anulowano operację deszyfrowania.",
        "error_decrypt_file": "Nie udało się przetworzyć pliku {file}.\n{error}",
        "author_bar": "Autor: Bartłomiej Hodio - \nWydział Informatyki Śledczej Zarządu w Radomiu Centralnego Biura Zwalczania Cyberprzestępczości",
        "version_bar": "Wersja 1.3 | 2025"
    },
}

# === Detekcja języka systemu ===
def _get_system_language():
    import locale
    try:
        lang = locale.getdefaultlocale()[0]
        if lang.startswith("pl_") or lang.startswith("PL_"):
            return "pl"
        elif lang.startswith("en_") or lang.startswith("EN_") or lang is None:
            return "en"
    except Exception:
        pass
    # Fallback based on OS
    import platform
    if platform.system() == "Windows" and locale.getlocale()[0] == "pl_PL":
        return "pl"
    return "en"


class EncryptorWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(TRANSLATIONS["en"]["title"])
        self.setMinimumSize(800, 600)

        # Atrybuty
        self.selected_files = []
        self.current_language = _get_system_language()

        # ----------------------------------------------------------------------
        # Ustalenie ścieżki bazowej w zależności od tego, czy program jest
        # uruchomiony normalnie (z pliku .py), czy spakowany w EXE (PyInstaller).
        # ----------------------------------------------------------------------
        if getattr(sys, 'frozen', False):
            # Gdy aplikacja jest "spakowana" przez PyInstaller:
            base_path = sys._MEIPASS
        else:
            # Gdy uruchamiasz bezpośrednio z pliku .py
            base_path = os.path.dirname(os.path.abspath(__file__))

        # Ścieżka do pliku logo (umieszczonego obok głównego skryptu).
        self.logo_path = os.path.join(base_path, "logo.png")

        # Tworzymy centralny widget i główny layout pionowy
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        self.main_layout = QVBoxLayout()
        central_widget.setLayout(self.main_layout)

        # --- Górny obszar złożony z 2 paneli: logo (lewa) i prawa część z kontrolkami ---
        self.top_layout = QHBoxLayout()
        self.main_layout.addLayout(self.top_layout)

        # Panel lewy: logo
        self.logo_label = QLabel()
        self.logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        if os.path.exists(self.logo_path):
            pixmap = QPixmap(self.logo_path)
            scaled_pixmap = pixmap.scaled(
                300, 300,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
            self.logo_label.setPixmap(scaled_pixmap)
        else:
            self.logo_label.setText(TRANSLATIONS[self.current_language]["pdf_not_encrypted_info"])

        self.top_layout.addWidget(self.logo_label)

        # Panel prawy: tutaj będą przyciski, pola tekstowe, itp.
        self.right_layout = QVBoxLayout()
        self.top_layout.addLayout(self.right_layout)

        # === Wybór języka na górze (jak zwykle) ===
        lang_label = QLabel(TRANSLATIONS[self.current_language]["lang_label"])
        lang_label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        self.lang_combo = QComboBox()
        self.lang_combo.addItems([
            TRANSLATIONS[self.current_language]["lang_pl"],
            TRANSLATIONS[self.current_language]["lang_en"]
        ])
        index_pl = 0 if self.current_language == "pl" else 1
        self.lang_combo.setCurrentIndex(index_pl)  # start with system language
        self.lang_combo.currentIndexChanged.connect(self.on_language_changed)
        lang_layout = QHBoxLayout()
        lang_layout.addWidget(lang_label)
        lang_layout.addWidget(self.lang_combo)
        lang_layout.addStretch()
        self.right_layout.addLayout(lang_layout)

        # Etykieta informacyjna
        self.label_info = QLabel(
            TRANSLATIONS[self.current_language]["info_text"]
        )
        self.right_layout.addWidget(self.label_info)

        # Przycisk wybierania plików
        self.btn_browse = QPushButton(TRANSLATIONS[self.current_language]["browse_btn"])
        self.btn_browse.clicked.connect(self.browse_files)
        self.right_layout.addWidget(self.btn_browse)

        # CheckBox do przełączania trybu deszyfrowania (bezpośrednio pod przyciskiem)
        self.checkbox_decrypt = QCheckBox(
            TRANSLATIONS[self.current_language]["decrypt_checkbox_text"]
        )

        # Tabela z wybranymi plikami
        self.table_files = QTableWidget()
        self.table_files.setColumnCount(2)
        self.table_files.setHorizontalHeaderLabels([
            TRANSLATIONS[self.current_language]["table_header_name"],
            TRANSLATIONS[self.current_language]["table_header_path"]
        ])
        self.table_files.horizontalHeader().setStretchLastSection(True)
        self.right_layout.addWidget(self.table_files)

        # Pole na hasło
        self.label_password = QLabel(TRANSLATIONS[self.current_language]["password_label"])

        self.edit_password = QLineEdit()
        self.edit_password.setEchoMode(QLineEdit.EchoMode.Password)
        self.right_layout.addWidget(self.edit_password)

        # Przycisk przetworzenia (szyfrowanie / deszyfrowanie)
        self.btn_process = QPushButton(
            TRANSLATIONS[self.current_language]["process_btn_encrypted"]
        )
        self.btn_process.setFont(QFont("Tahoma", 18, QFont.Weight.Bold))
        self.btn_process.clicked.connect(self.process_files)
        self.right_layout.addWidget(self.btn_process)

        # Dodajemy pusty "rozszerzacz", żeby kontrolki były wyrównane do góry
        self.right_layout.addStretch()

        # --- Author bar na dole ---
        self.author_bar = QLabel("<b>Autor: Bartłomiej Hodio - Wydział Informatyki Śledczej Zarządu w Radomiu Centralnego Biura Zwalczania Cyberprzestępczości</b>")
        self.author_bar.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.main_layout.addWidget(self.author_bar)

         # === Wybór języka ===
        self.lang_combo = QComboBox()
        self.lang_combo.addItems(["Polski (PL)", "English (EN)"])
        index_pl = 0 if self.current_language == "pl" else 1
        index_en = 1 - index_pl
        self.lang_combo.setCurrentIndex(index_pl)  # start with system language
        self.lang_combo.currentIndexChanged.connect(self.on_language_changed)
        self.top_layout.addWidget(self.lang_combo)

        # === Wersja na dole ===
        self.author_bar = QLabel(
            f"<b>{TRANSLATIONS[self.current_language]['version_bar']}</b>"
        )
        self.author_bar.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.main_layout.addWidget(self.author_bar)


    # ---------------------------------------------------------
    # Metody obsługi interfejsu
    # ---------------------------------------------------------
    def browse_files(self):
        """
        Otwiera okno dialogowe do wyboru wielu plików.
        Obsługujemy tylko PDF.
        """
        files, _ = QFileDialog.getOpenFileNames(
            self,
            "Wybierz pliki",
            "",
            "Pliki PDF (*.pdf)"
        )
        if files:
            self.selected_files = files
            # Uaktualniamy tabelę
            self.update_table()

    def update_table(self):
        """
        Uzupełnia tabelę na podstawie listy self.selected_files.
        """
        self.table_files.setRowCount(len(self.selected_files))

        for row_index, file_path in enumerate(self.selected_files):
            file_name = os.path.basename(file_path)
            item_name = QTableWidgetItem(file_name)
            item_path = QTableWidgetItem(file_path)

            self.table_files.setItem(row_index, 0, item_name)
            self.table_files.setItem(row_index, 1, item_path)

    def process_files(self):
        """
        Główna metoda - szyfruje lub deszyfruje wybrane pliki PDF.
        """
        if not self.selected_files:
            QMessageBox.warning(
                self,
                TRANSLATIONS[self.current_language]["error_no_files_selected"]
            )
            return

        decrypt_mode = self.checkbox_decrypt.isChecked()
        password = self.edit_password.text().strip()

        # W przypadku szyfrowania PDF wymagamy hasła min. 6 znaków
        if not decrypt_mode:
            if len(password) < 6:
                QMessageBox.warning(
                    self,
                    TRANSLATIONS[self.current_language]["error_no_files_selected"]
                )
                return

        # Zapytaj o docelowy katalog do zapisu plików
        save_dir = QFileDialog.getExistingDirectory(
            self,
            TRANSLATIONS[self.current_language]["save_dir_title"]
        )
        if not save_dir:
            return

        # Przetworzenie każdego z plików po kolei
        for idx, input_file in enumerate(self.selected_files, start=1):
            base_name = os.path.splitext(os.path.basename(input_file))[0]
            file_ext = os.path.splitext(input_file)[1].lower()

            # Pomijamy nie-PDF (choć z filtrem w browse_files raczej i tak nie wybierzemy innych)
            if file_ext != ".pdf":
                continue

            # Dodamy sufiks do nazwy wyjściowej
            if decrypt_mode:
                mode_suffix = "_decrypted"
            else:
                mode_suffix = "_encrypted"

            output_file = os.path.join(save_dir, f"{base_name}{mode_suffix}{idx}{file_ext}")

            try:
                # Normalizujemy ścieżki
                in_path = os.path.normpath(os.path.abspath(input_file))
                out_path = os.path.normpath(os.path.abspath(output_file))

                if decrypt_mode:
                    self.decrypt_pdf(in_path, out_path)
                else:
                    self.encrypt_pdf(in_path, out_path, password)

            except Exception as e:
                QMessageBox.critical(
                    self,
                    TRANSLATIONS[self.current_language]["error_no_files_selected"],
                    TRANSLATIONS[self.current_language]["error_decrypt_file"].format(
                        file=input_file, error=str(e)
                    )
                )
                continue

        QMessageBox.information(
            self,
            TRANSLATIONS[self.current_language]["success_message"]
        )

    # ---------------------------------------------------------
    # PDF - szyfrowanie i deszyfrowanie
    # ---------------------------------------------------------
    def encrypt_pdf(self, input_file, output_file, password):
        """
        Szyfruje plik PDF za pomocą PyPDF2 i zapisuje go pod podaną ścieżką output_file.
        """
        try:
            pdf_reader = PdfReader(input_file)
            pdf_writer = PdfWriter()

            for page in pdf_reader.pages:
                pdf_writer.add_page(page)

            pdf_writer.encrypt(password)

            with open(output_file, "wb") as out:
                pdf_writer.write(out)
        except Exception as e:
            raise e

    def decrypt_pdf(self, input_file, output_file):
        """
        Deszyfruje plik PDF (z prośbą o hasło w okienku) i zapisuje go bez hasła.
        """
        try:
            pdf_reader = PdfReader(input_file)

            if not pdf_reader.is_encrypted:
                # Plik nie jest zaszyfrowany - kopiujemy bez zmian
                pdf_writer = PdfWriter()
                for page in pdf_reader.pages:
                    pdf_writer.add_page(page)

                with open(output_file, "wb") as out:
                    pdf_writer.write(out)
                return

            # Jeżeli plik jest zaszyfrowany, prosimy użytkownika o hasło
            while True:
                password, ok = self.get_password_dialog(
                    TRANSLATIONS[self.current_language]["password_prompt_decryption"]
                )
                if not ok:
                    # Anulowano
                    raise ValueError(
                        TRANSLATIONS[self.current_language]["decryption_cancelled_error"]
                    )

                # W niektórych wersjach PyPDF2 .decrypt() zwraca 0 (błąd) lub 1/2 (sukces)
                success = pdf_reader.decrypt(password)
                if success == 0:
                    QMessageBox.critical(
                        self,
                        TRANSLATIONS[self.current_language]["error_no_files_selected"],
                        TRANSLATIONS[self.current_language]["wrong_password_error"]
                    )
                else:
                    break

            # Zapisujemy plik bez hasła
            pdf_writer = PdfWriter()
            for page in pdf_reader.pages:
                pdf_writer.add_page(page)

            with open(output_file, "wb") as out:
                pdf_writer.write(out)

        except Exception as e:
            raise e

    def get_password_dialog(self, prompt):
        """
        Proste okienko dialogowe do pytania o hasło w trakcie deszyfrowania PDF.
        Zwraca krotkę (password, ok).
        """
        dlg = QLineEdit(self)
        dlg.setEchoMode(QLineEdit.EchoMode.Password)

        msg_box = QMessageBox(self)
        msg_box.setWindowTitle(TRANSLATIONS[self.current_language]["error_no_files_selected"])
        msg_box.setIcon(QMessageBox.Icon.Question)
        msg_box.setText(prompt)
        msg_box.setInformativeText("Wpisz hasło, aby kontynuować.")
        msg_box.setStandardButtons(QMessageBox.StandardButton.Ok | QMessageBox.StandardButton.Cancel)

        # Wstawiamy QLineEdit do układu QMessageBox
        layout = msg_box.layout()
        layout.addWidget(dlg, layout.rowCount(), 1, 1, layout.columnCount())

        ret = msg_box.exec()
        if ret == QMessageBox.StandardButton.Ok.value:
            return dlg.text(), True
        else:
            return None, False

    def on_language_changed(self, index):
        """
        Obsługa zmiany języka w ComboBoxie.
        """
        # 0 = Polski (PL), 1 = English (EN)
        new_lang = "pl" if index == 0 else "en"
        self.current_language = new_lang

    def on_checkbox_decrypt_toggled(self, checked):
        """
        Zmiana etykiety przycisku i ukrywanie/pokazywanie pól hasła:
        - Gdy checkBox zaznaczony: Deszyfruj + ukryj pola hasła
        - Gdy odznaczony: Szyfruj + pokaż pola hasła
        """
        if checked:
            self.btn_process.setText(TRANSLATIONS[self.current_language]["process_btn_decrypted"])
            self.label_password.hide()
            self.edit_password.hide()
        else:
            self.btn_process.setText(TRANSLATIONS[self.current_language]["process_btn_encrypted"])
            self.label_password.show()
            self.edit_password.show()


def main():
    app = QApplication(sys.argv)
    window = EncryptorWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
