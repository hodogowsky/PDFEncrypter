import sys
import os
import io
import customtkinter as ctk
from tkinter import filedialog, messagebox
import tkinter as tk
from PIL import Image, ImageTk

# --- PDF ---
from PyPDF2 import PdfReader, PdfWriter
try:
    import fitz  # PyMuPDF
    HAS_FITZ = True
except ImportError:
    HAS_FITZ = False

# === Tłumaczenia ===
TRANSLATIONS = {
    "en": {
        "title": "PDF Encrypter",
        "lang_label": "Language",
        "lang_pl": "Polski (PL)",
        "lang_en": "English (EN)",
        "info_text": "Add password protection to your PDF files or remove it from encrypted documents.\n\nAdd a password to protect your files, or switch to Decrypt mode to open password-protected PDFs.",
        "browse_btn": "Browse Files",
        "decrypt_checkbox_text": "Decrypt mode",
        "table_header_name": "File Name",
        "table_header_path": "Path",
        "clear_btn": "Clear",
        "password_placeholder": "Enter password",
        "password_label": "Password",
        "process_btn_encrypted": "Encrypt",
        "process_btn_decrypted": "Decrypt",
        "error_no_files_selected": "No files selected",
        "password_min_chars_error": "Password must be at least 6 characters",
        "save_dir_title": "Choose output folder",
        "success_message": "Done!",
        "password_prompt_decryption": "Enter PDF password",
        "wrong_password_error": "Incorrect password. Please try again.",
        "decryption_cancelled_error": "Decryption cancelled.",
        "error_decrypt_file": "Error processing {file}:\n{error}",
        "author_bar": "Bartłomiej Hodio",
        "version_bar": "Version 1.3",
        "about_title": "About",
        "about_technologies": "Technologies",
        "about_shortcuts": "Shortcuts",
        "status_processing": "Processing: {name}…",
        "status_done": "{count} file(s) done",
        "status_error": "{done} done, {errors} error(s)",
        "sidebar_browse": "Browse Files",
        "sidebar_clear": "Clear",
        "sidebar_encrypt": "Encrypt",
        "sidebar_decrypt": "Decrypt",
        "sidebar_about": "About",
        "empty_files": "Drop PDF files here or click Browse",
        "preview_panel": "Page Preview",
        "rotate_all": "Rotate All ↻",
        "rotate_all_ccw": "Rotate All ↺",
        "page_label": "Page",
        "no_preview": "PDF preview not available.\nInstall PyMuPDF: pip install PyMuPDF",
    },
    "pl": {
        "title": "PDF Encrypter",
        "lang_label": "Język",
        "lang_pl": "Polski (PL)",
        "lang_en": "English (EN)",
        "info_text": "Chroń swoje pliki PDF hasłem lub odblokuj dokumenty zaszyfrowane.\n\nDodaj hasło do plików lub przełącz tryb na Deszyfruj, aby otworzyć chronione dokumenty.",
        "browse_btn": "Przeglądaj pliki",
        "decrypt_checkbox_text": "Tryb deszyfrowania",
        "table_header_name": "Nazwa pliku",
        "table_header_path": "Ścieżka",
        "clear_btn": "Wyczyść",
        "password_placeholder": "Wpisz hasło",
        "password_label": "Hasło",
        "process_btn_encrypted": "Szyfruj",
        "process_btn_decrypted": "Deszyfruj",
        "error_no_files_selected": "Nie wybrano plików",
        "password_min_chars_error": "Hasło musi mieć przynajmniej 6 znaków",
        "save_dir_title": "Wybierz folder docelowy",
        "success_message": "Gotowe!",
        "password_prompt_decryption": "Wpisz hasło do PDF",
        "wrong_password_error": "Nieprawidłowe hasło. Spróbuj ponownie.",
        "decryption_cancelled_error": "Deszyfrowanie anulowane.",
        "error_decrypt_file": "Błąd przetwarzania {file}:\n{error}",
        "author_bar": "Bartłomiej Hodio",
        "version_bar": "Wersja 1.3",
        "about_title": "O programie",
        "about_technologies": "Technologie",
        "about_shortcuts": "Skróty",
        "status_processing": "Przetwarzanie: {name}…",
        "status_done": "{count} plik(ów) ukończonych",
        "status_error": "{done} ukończonych, {errors} błąd(ów)",
        "sidebar_browse": "Przeglądaj pliki",
        "sidebar_clear": "Wyczyść",
        "sidebar_encrypt": "Szyfruj",
        "sidebar_decrypt": "Deszyfruj",
        "sidebar_about": "O programie",
        "empty_files": "Wciagnij pliki PDF tutaj lub kliknij Przeglądaj",
        "preview_panel": "Podglad stron",
        "rotate_all": "Obracaj wszystko ↻",
        "rotate_all_ccw": "Obracaj wszystko ↺",
        "page_label": "Strona",
        "no_preview": "Podglad PDF niedostepny.\nZainstaluj PyMuPDF: pip install PyMuPDF",
    },
}

# === Kolory w stylu Fork ===
FORK_BLUE = "#0078d4"
FORK_BLUE_LIGHT = "#e8f4fd"
FORK_BLUE_DARK = "#006cbd"
FORK_GREEN = "#107c10"
FORK_RED = "#d63434"
FORK_SIDEBAR = "#f3f6f9"
FORK_SIDEBAR_ACTIVE = "#ffffff"
FORK_SIDEBAR_HOVER = "#e8f4fd"
FORK_BG = "#f7f9fc"
FORK_CARD = "#ffffff"
FORK_TEXT = "#1a1a2e"
FORK_TEXT_LIGHT = "#5a6a7a"
FORK_BORDER = "#e1e8ef"
FORK_INPUT_BG = "#ffffff"
FORK_INPUT_BORDER = "#d0d8e0"
FORK_SECONDARY_BG = "#f0f4f8"
FORK_SECONDARY_HOVER = "#e0e8f0"


class PreviewPanel(ctk.CTkFrame):
    """Panel z podgladem stron PDF."""

    def __init__(self, parent, app_ref=None, **kwargs):
        super().__init__(parent, **kwargs)
        self.app_ref = app_ref
        self.pages = []  # list of dicts: file_path, page_idx, rotation, checked, img_ref, widgets
        self._build_ui()

    def _build_ui(self):
        self.preview_header = ctk.CTkFrame(self, fg_color="transparent")
        self.preview_header.pack(fill="x", padx=16, pady=(16, 8))

        self.preview_title = ctk.CTkLabel(
            self.preview_header, text="Page Preview",
            font=ctk.CTkFont(size=14, weight="bold"), text_color=FORK_TEXT
        )
        self.preview_title.pack(side="left")

        self.rotate_all_btn = ctk.CTkButton(
            self.preview_header, text="Rotate All \u21bb",
            font=ctk.CTkFont(size=11), height=28, width=120,
            corner_radius=6, fg_color=FORK_BLUE, hover_color=FORK_BLUE_DARK,
            text_color="#ffffff"
        )
        self.rotate_all_btn.pack(side="right", padx=(8, 0))
        self.rotate_all_btn.bind("<Button-1>", lambda e: self._rotate_all(90))

        self.rotate_all_ccw_btn = ctk.CTkButton(
            self.preview_header, text="Rotate All \u21ba",
            font=ctk.CTkFont(size=11), height=28, width=120,
            corner_radius=6, fg_color=FORK_BLUE, hover_color=FORK_BLUE_DARK,
            text_color="#ffffff"
        )
        self.rotate_all_ccw_btn.pack(side="right", padx=(4, 0))
        self.rotate_all_ccw_btn.bind("<Button-1>", lambda e: self._rotate_all(-90))

        self.page_count_label = ctk.CTkLabel(
            self.preview_header, text="0 pages",
            font=ctk.CTkFont(size=11), text_color=FORK_TEXT_LIGHT
        )
        self.page_count_label.pack(side="right", padx=(8, 0))

        # Scrollable content area using Canvas + Frame
        self.content_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.content_frame.pack(fill="both", expand=True, padx=16, pady=(4, 16))

        self.canvas = tk.Canvas(self.content_frame, bg=FORK_BG, highlightthickness=0)
        self.canvas.pack(side="left", fill="both", expand=True)

        self.scrollbar = ctk.CTkScrollbar(
            self.content_frame, orientation="vertical",
            command=self.canvas.yview, fg_color=FORK_SECONDARY_BG
        )
        self.scrollbar.pack(side="right", fill="y", padx=(4, 0))
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.inner_frame = ctk.CTkFrame(self.canvas, fg_color="transparent")
        self.canvas.create_window((0, 0), window=self.inner_frame, anchor="nw")

        self.inner_frame.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))

        self.no_preview_label = ctk.CTkLabel(
            self.inner_frame, text="", font=ctk.CTkFont(size=13), text_color=FORK_TEXT_LIGHT
        )
        self.no_preview_label.pack(expand=True)

        self._update_page_count()

    def _update_page_count(self):
        count = len(self.pages)
        word = "page" if count == 1 else "pages"
        self.page_count_label.configure(text=f"{count} {word}")

    def clear(self):
        # Destroy all tracked page widgets
        for page in self.pages:
            for w in page["widgets"]:
                if hasattr(w, "destroy"):
                    w.destroy()
        self.pages.clear()

        # Destroy all widgets in inner_frame
        for w in self.inner_frame.winfo_children():
            w.destroy()

        # Recreate no-preview label
        self.no_preview_label = ctk.CTkLabel(
            self.inner_frame, text="", font=ctk.CTkFont(size=13), text_color=FORK_TEXT_LIGHT
        )
        self.no_preview_label.pack(expand=True)

        # Reset canvas scroll
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        self._update_page_count()

    def add_pages_from_file(self, file_path):
        if not HAS_FITZ:
            self.no_preview_label.configure(text=TRANSLATIONS[self._get_lang()]["no_preview"])
            self.no_preview_label.pack(expand=True)
            return

        try:
            doc = fitz.open(file_path)
            if len(doc) == 0:
                doc.close()
                return

            t = TRANSLATIONS[self._get_lang()]

            # Hide no-preview message
            self.no_preview_label.pack_forget()

            for page_idx in range(len(doc)):
                page = doc[page_idx]
                zoom = 1.5
                matrix = fitz.Matrix(zoom, zoom)
                pix = page.get_pixmap(matrix=matrix)
                img_data = pix.tobytes("png")
                pil_img = Image.open(io.BytesIO(img_data))
                max_w = 240
                ratio = max_w / pil_img.width
                new_h = int(pil_img.height * ratio)
                pil_img = pil_img.resize((max_w, new_h), Image.LANCZOS)
                tk_img = ImageTk.PhotoImage(pil_img)

                row_frame = ctk.CTkFrame(self.inner_frame, fg_color=FORK_BG, corner_radius=8)
                row_frame.pack(fill="x", pady=(4, 0))

                check_var = ctk.BooleanVar(value=True)
                check = ctk.CTkCheckBox(
                    row_frame, variable=check_var,
                    text=f"{t['page_label']} {page_idx + 1}",
                    font=ctk.CTkFont(size=12), width=80
                )
                check.pack(side="left", padx=(10, 6), pady=8)

                img_label = ctk.CTkLabel(row_frame, image=tk_img, text="")
                img_label.image = tk_img
                img_label.pack(side="left", padx=(6, 6))

                btn_frame = ctk.CTkFrame(row_frame, fg_color="transparent")
                btn_frame.pack(side="right", padx=(6, 10))

                rot_btn = ctk.CTkButton(
                    btn_frame, text="↻", width=32, height=32,
                    font=ctk.CTkFont(size=14), corner_radius=6,
                    fg_color=FORK_SECONDARY_BG, hover_color=FORK_SECONDARY_HOVER,
                    text_color=FORK_TEXT, border_width=1, border_color=FORK_BORDER
                )
                rot_btn.pack(side="right", padx=1)
                rot_btn.bind("<Button-1>", lambda e, p=page_idx, f=file_path: self._rotate_page(f, p, 90))

                rot_ccw_btn = ctk.CTkButton(
                    btn_frame, text="↺", width=32, height=32,
                    font=ctk.CTkFont(size=14), corner_radius=6,
                    fg_color=FORK_SECONDARY_BG, hover_color=FORK_SECONDARY_HOVER,
                    text_color=FORK_TEXT, border_width=1, border_color=FORK_BORDER
                )
                rot_ccw_btn.pack(side="right", padx=1)
                rot_ccw_btn.bind("<Button-1>", lambda e, p=page_idx, f=file_path: self._rotate_page(f, p, -90))

                self.pages.append({
                    "file_path": file_path,
                    "page_idx": page_idx,
                    "rotation": 0,
                    "checked": check_var,
                    "img_ref": tk_img,
                    "widgets": [row_frame, check, img_label, btn_frame, rot_btn, rot_ccw_btn]
                })

            doc.close()
            self._update_page_count()
        except Exception as e:
            self.no_preview_label.configure(text=f"Error: {e}")
            self.no_preview_label.pack(expand=True)

    def _rotate_page(self, file_path, page_idx, angle):
        for p in self.pages:
            if p["file_path"] == file_path and p["page_idx"] == page_idx:
                p["rotation"] = (p["rotation"] + angle) % 360
                return

    def _rotate_all(self, angle):
        for p in self.pages:
            p["rotation"] = (p["rotation"] + angle) % 360

    def get_page_rotation(self, file_path, page_idx):
        for p in self.pages:
            if p["file_path"] == file_path and p["page_idx"] == page_idx:
                return p["rotation"]
        return 0

    def is_page_checked(self, file_path, page_idx):
        for p in self.pages:
            if p["file_path"] == file_path and p["page_idx"] == page_idx:
                return p["checked"].get()
        return True

    def _get_lang(self):
        if self.app_ref:
            return self.app_ref.current_language
        return "en"


class EncryptorApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.selected_files = []
        self.current_language = "en"
        self.decrypt_mode = False

        ctk.set_appearance_mode("light")

        self.title(TRANSLATIONS["en"]["title"])
        self.geometry("1050x680")
        self.minsize(900, 550)

        # === SIDEBAR ===
        self.sidebar = ctk.CTkFrame(self, fg_color=FORK_SIDEBAR, width=240)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)
        self._build_sidebar()

        # === PREVIEW PANEL ===
        self.preview_panel = PreviewPanel(self, app_ref=self, fg_color=FORK_BG)
        self.preview_panel.pack(side="left", fill="both", expand=True, padx=(8, 0))
        self.preview_panel.pack_propagate(False)
        self.preview_panel.configure(width=320)

        # === MAIN CONTENT ===
        self.main_frame = ctk.CTkFrame(self, fg_color=FORK_BG)
        self.main_frame.pack(side="left", fill="both", expand=True)

        # Top bar
        self.top_bar = ctk.CTkFrame(self.main_frame, fg_color=FORK_CARD, height=56)
        self.top_bar.pack(fill="x")
        self.top_bar.pack_propagate(False)

        self.lang_label = ctk.CTkLabel(
            self.top_bar, text="Language", font=ctk.CTkFont(size=13), text_color=FORK_TEXT_LIGHT
        )
        self.lang_label.pack(side="left", padx=(24, 8), pady=0)

        self.lang_var = ctk.StringVar(value=TRANSLATIONS["en"]["lang_en"])
        self.lang_combo = ctk.CTkComboBox(
            self.top_bar,
            values=[TRANSLATIONS["pl"]["lang_pl"], TRANSLATIONS["en"]["lang_en"]],
            variable=self.lang_var,
            width=180,
            font=ctk.CTkFont(size=13),
            corner_radius=6,
            fg_color=FORK_INPUT_BG,
            button_color=FORK_BLUE,
            button_hover_color=FORK_BLUE_DARK,
            border_width=1,
            border_color=FORK_BORDER,
            command=self._on_lang_select
        )
        self.lang_combo.pack(side="left", padx=(0, 24), pady=10)

        # Scrollable content
        self.scroll = ctk.CTkScrollableFrame(self.main_frame, fg_color="transparent")
        self.scroll.pack(fill="both", expand=True, padx=32, pady=24)

        # Widgets that will be updated on language change
        self.info_label = None
        self.pwd_label = None
        self.pwd_entry = None
        self.show_pwd_btn = None
        self.decrypt_check = None
        self.process_btn = None
        self.browse_btn = None
        self.clear_btn = None
        self.status_label = None
        self.author_label = None
        self.version_label = None
        self.about_label = None

        self._build_main()
        self._update_language()

    def _build_sidebar(self):
        # Logo
        logo_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        logo_frame.pack(fill="x", padx=16, pady=(20, 12))

        ctk.CTkLabel(logo_frame, text="🔒", font=ctk.CTkFont(size=28), text_color=FORK_BLUE).pack(side="left")
        ctk.CTkLabel(logo_frame, text="PDF\nEncrypter", font=ctk.CTkFont(size=16, weight="bold"), text_color=FORK_TEXT).pack(side="left", padx=(6, 0))

        ctk.CTkFrame(self.sidebar, height=1, fg_color=FORK_BORDER).pack(fill="x", padx=16, pady=12)

        # FILE section
        ctk.CTkLabel(self.sidebar, text="FILE", font=ctk.CTkFont(size=10, weight="bold"), text_color=FORK_TEXT_LIGHT).pack(fill="x", padx=(24, 24), pady=(8, 4))

        self.btn_browse_sidebar = self._sidebar_btn("📂 Browse Files", self.browse_files)
        self.btn_clear_sidebar = self._sidebar_btn("🗑️ Clear", self.clear_files)

        ctk.CTkFrame(self.sidebar, height=1, fg_color=FORK_BORDER).pack(fill="x", padx=16, pady=4)

        # MODE section
        ctk.CTkLabel(self.sidebar, text="MODE", font=ctk.CTkFont(size=10, weight="bold"), text_color=FORK_TEXT_LIGHT).pack(fill="x", padx=(24, 24), pady=(8, 4))

        self.btn_encrypt_sidebar = self._sidebar_btn("🔒 Encrypt", lambda: self._set_mode(False))
        self.btn_decrypt_sidebar = self._sidebar_btn("🔓 Decrypt", lambda: self._set_mode(True))

        ctk.CTkFrame(self.sidebar, height=1, fg_color=FORK_BORDER).pack(fill="x", padx=16, pady=4)

        # INFO section
        ctk.CTkLabel(self.sidebar, text="INFO", font=ctk.CTkFont(size=10, weight="bold"), text_color=FORK_TEXT_LIGHT).pack(fill="x", padx=(24, 24), pady=(8, 4))

        self.btn_about_sidebar = self._sidebar_btn("ℹ️ About", self.show_about)

        # Version
        self.sidebar_version = ctk.CTkLabel(self.sidebar, text="Version 1.3", font=ctk.CTkFont(size=10), text_color=FORK_TEXT_LIGHT)
        self.sidebar_version.pack(side="bottom", fill="x", padx=16, pady=16)

        self._set_sidebar_active(False)

    def _sidebar_btn(self, text, callback):
        btn = ctk.CTkButton(
            self.sidebar, text=text, font=ctk.CTkFont(size=13), height=34,
            corner_radius=6, fg_color="transparent", hover_color=FORK_SIDEBAR_HOVER,
            text_color=FORK_TEXT, anchor="w"
        )
        btn.pack(fill="x", pady=1, padx=16)
        btn.bind("<Button-1>", lambda e: callback())
        return btn

    def _set_sidebar_active(self, decrypt):
        if decrypt:
            self.btn_decrypt_sidebar.configure(fg_color=FORK_BLUE, text_color="#ffffff")
            self.btn_encrypt_sidebar.configure(fg_color="transparent", text_color=FORK_TEXT)
        else:
            self.btn_encrypt_sidebar.configure(fg_color=FORK_BLUE, text_color="#ffffff")
            self.btn_decrypt_sidebar.configure(fg_color="transparent", text_color=FORK_TEXT)

    def _set_mode(self, decrypt):
        self.decrypt_mode = decrypt
        self.decrypt_check.select() if decrypt else self.decrypt_check.deselect()
        self._set_sidebar_active(decrypt)
        self._update_ui_texts()

    def _build_main(self):
        # Info card
        self.info_frame = ctk.CTkFrame(self.scroll, fg_color=FORK_BLUE_LIGHT, corner_radius=10)
        self.info_frame.pack(fill="x", pady=(0, 20))
        self.info_label = ctk.CTkLabel(
            self.info_frame, text="", font=ctk.CTkFont(size=13), text_color=FORK_BLUE, anchor="w"
        )
        self.info_label.pack(padx=16, pady=(14, 14))

        # Divider
        ctk.CTkFrame(self.scroll, height=1, fg_color=FORK_BORDER).pack(fill="x", pady=(0, 20))

        # Password card
        self.pwd_card = ctk.CTkFrame(self.scroll, fg_color=FORK_CARD, corner_radius=10)
        self.pwd_card.pack(fill="x", pady=(0, 20))
        self.pwd_card.pack_propagate(False)
        self.pwd_card.configure(height=80)

        self.pwd_inner = ctk.CTkFrame(self.pwd_card, fg_color="transparent")
        self.pwd_inner.pack(fill="both", expand=True, padx=16, pady=16)

        self.pwd_label = ctk.CTkLabel(
            self.pwd_inner, text="Password", font=ctk.CTkFont(size=14, weight="bold"), text_color=FORK_TEXT
        )
        self.pwd_label.pack(side="left", padx=(0, 12))

        self.pwd_entry = ctk.CTkEntry(
            self.pwd_inner, placeholder_text="Enter password", font=ctk.CTkFont(size=14),
            height=36, corner_radius=6, fg_color=FORK_INPUT_BG, border_width=2,
            border_color=FORK_INPUT_BORDER, text_color=FORK_TEXT, show="•"
        )
        self.pwd_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))

        self.show_pwd_btn = ctk.CTkButton(
            self.pwd_inner, text="👁", width=40, height=36, corner_radius=6,
            font=ctk.CTkFont(size=16), text_color=FORK_TEXT_LIGHT, hover_color=FORK_SECONDARY_HOVER,
            fg_color=FORK_SECONDARY_BG, border_width=1, border_color=FORK_BORDER
        )
        self.show_pwd_btn.pack(side="left")
        self.show_pwd_btn.bind("<Button-1>", self._toggle_pwd)

        # Checkbox
        check_frame = ctk.CTkFrame(self.scroll, fg_color="transparent")
        check_frame.pack(fill="x", pady=(0, 24))

        self.decrypt_var = ctk.BooleanVar(value=False)
        self.decrypt_check = ctk.CTkCheckBox(
            check_frame, text="", font=ctk.CTkFont(size=14), variable=self.decrypt_var,
            corner_radius=6, text_color=FORK_TEXT
        )
        self.decrypt_check.pack()
        self.decrypt_check.bind("<<CheckbuttonReleased>>", self._on_checkbox)

        # File list card
        self.file_card = ctk.CTkFrame(self.scroll, fg_color=FORK_CARD, corner_radius=10)
        self.file_card.pack(fill="both", expand=True, pady=(0, 24))
        self.file_card.pack_propagate(False)

        # Header
        header = ctk.CTkFrame(self.file_card, fg_color=FORK_BG, height=40)
        header.pack(fill="x", side="top")
        header.pack_propagate(False)

        self.tbl_name_hdr = ctk.CTkLabel(header, text="  File Name", font=ctk.CTkFont(size=12, weight="bold"), text_color=FORK_TEXT_LIGHT)
        self.tbl_name_hdr.pack(side="left", fill="x", expand=True, pady=8)

        self.tbl_path_hdr = ctk.CTkLabel(header, text="Path", font=ctk.CTkFont(size=12, weight="bold"), text_color=FORK_TEXT_LIGHT)
        self.tbl_path_hdr.pack(side="right", fill="x", expand=True, padx=(0, 16), pady=8)

        # File list area
        self.file_list_frame = ctk.CTkScrollableFrame(self.file_card, fg_color="transparent")
        self.file_list_frame.pack(fill="both", expand=True)

        self.empty_label = ctk.CTkLabel(
            self.file_list_frame, text="Drop PDF files here or click Browse",
            font=ctk.CTkFont(size=14), text_color="#c0c8d0"
        )
        self.empty_label.pack(expand=True)

        # Action buttons card
        self.actions_card = ctk.CTkFrame(self.scroll, fg_color=FORK_CARD, corner_radius=10)
        self.actions_card.pack(fill="x", pady=(0, 24))
        self.actions_card.pack_propagate(False)
        self.actions_card.configure(height=56)

        self.actions_inner = ctk.CTkFrame(self.actions_card, fg_color="transparent")
        self.actions_inner.pack(fill="both", expand=True, padx=24, pady=10)

        self.browse_btn = ctk.CTkButton(
            self.actions_inner, text="Browse Files…", font=ctk.CTkFont(size=14), height=36,
            corner_radius=6, fg_color=FORK_SECONDARY_BG, hover_color=FORK_SECONDARY_HOVER,
            text_color=FORK_TEXT, border_width=1, border_color=FORK_BORDER
        )
        self.browse_btn.pack(side="left")
        self.browse_btn.bind("<Button-1>", lambda e: self.browse_files())

        self.clear_btn = ctk.CTkButton(
            self.actions_inner, text="🗑️ Clear", font=ctk.CTkFont(size=14), height=36,
            corner_radius=6, fg_color=FORK_SECONDARY_BG, hover_color=FORK_SECONDARY_HOVER,
            text_color=FORK_TEXT, border_width=1, border_color=FORK_BORDER
        )
        self.clear_btn.pack(side="left", padx=(12, 0))
        self.clear_btn.bind("<Button-1>", lambda e: self.clear_files())

        self.process_btn = ctk.CTkButton(
            self.actions_inner, text="Encrypt", font=ctk.CTkFont(size=15, weight="bold"),
            height=36, width=140, corner_radius=6, fg_color=FORK_BLUE, hover_color=FORK_BLUE_DARK
        )
        self.process_btn.pack(side="right")
        self.process_btn.bind("<Button-1>", lambda e: self.process_files())

        # Status
        self.status_label = ctk.CTkLabel(self.scroll, text="", font=ctk.CTkFont(size=12), text_color=FORK_TEXT_LIGHT)
        self.status_label.pack(pady=(0, 8))

        # Footer
        footer = ctk.CTkFrame(self.scroll, fg_color="transparent")
        footer.pack(fill="x", pady=(8, 0))

        self.author_label = ctk.CTkLabel(footer, text="", font=ctk.CTkFont(size=11), text_color=FORK_TEXT_LIGHT)
        self.author_label.pack(side="left")

        self.version_label = ctk.CTkLabel(footer, text="Version 1.3", font=ctk.CTkFont(size=11), text_color=FORK_TEXT_LIGHT)
        self.version_label.pack(side="right")

        self.about_label = ctk.CTkLabel(
            footer, text="ℹ️ About", font=ctk.CTkFont(size=12, underline=True), text_color=FORK_BLUE, cursor="hand2"
        )
        self.about_label.pack(side="right", padx=(16, 0))
        self.about_label.bind("<Button-1>", lambda e: self.show_about())

        # Keyboard shortcuts
        self.bind("<Control-o>", lambda e: self.browse_files())
        self.bind("<Control-d>", lambda e: self.clear_files())
        self.bind("<Control-Return>", lambda e: self.process_files())

    def _update_language(self):
        """Update all UI text without recreating widgets."""
        lang = self.current_language
        t = TRANSLATIONS[lang]

        # Update lang combo values
        self.lang_combo.configure(values=[t["lang_pl"], t["lang_en"]])

        # Set lang_var to the value matching current language
        target_val = t["lang_pl"] if lang == "pl" else t["lang_en"]
        if target_val != self.lang_var.get():
            self.lang_var.set(target_val)

        # Update all text labels
        self.info_label.configure(text=t["info_text"])
        self.pwd_label.configure(text=t["password_label"])
        self.pwd_entry.configure(placeholder_text=t["password_placeholder"])
        self.decrypt_check.configure(text=t["decrypt_checkbox_text"])
        self.browse_btn.configure(text=t["browse_btn"])
        self.clear_btn.configure(text=f"🗑️ {t['clear_btn']}")
        self.process_btn.configure(text=t["process_btn_encrypted"] if not self.decrypt_mode else t["process_btn_decrypted"])
        self.author_label.configure(text=t["author_bar"])
        self.version_label.configure(text=t["version_bar"])
        self.about_label.configure(text=f"ℹ️ {t['about_title']}")
        self.sidebar_version.configure(text=t["version_bar"])

        # Update table headers
        self.tbl_name_hdr.configure(text=f"  {t['table_header_name']}")
        self.tbl_path_hdr.configure(text=t["table_header_path"])

        # Update sidebar buttons
        self.btn_browse_sidebar.configure(text="📂 " + t["sidebar_browse"])
        self.btn_clear_sidebar.configure(text="🗑️ " + t["sidebar_clear"])
        self.btn_about_sidebar.configure(text="ℹ️ " + t["sidebar_about"])
        self.btn_encrypt_sidebar.configure(text="🔒 " + t["sidebar_encrypt"])
        self.btn_decrypt_sidebar.configure(text="🔓 " + t["sidebar_decrypt"])

        # Update preview panel
        self.preview_panel.preview_title.configure(text=t["preview_panel"])
        self.preview_panel.rotate_all_btn.configure(text=t["rotate_all"])
        self.preview_panel.rotate_all_ccw_btn.configure(text=t["rotate_all_ccw"])

        # Update empty state label
        self.empty_label.configure(text=t["empty_files"])

        # Update status
        if self.decrypt_mode:
            self.status_label.configure(text=t["password_prompt_decryption"])
        else:
            self.status_label.configure(text="")

        # Update file list headers (only when files exist)
        if self.selected_files:
            self._refresh_file_list()

    def _refresh_file_list(self):
        """Refresh file list without recreating widgets."""
        for w in self.file_list_frame.winfo_children():
            w.destroy()
        self.empty_label.pack_forget()

        if not self.selected_files:
            self.empty_label.pack(fill="both", expand=True)
            return

        t = TRANSLATIONS[self.current_language]
        for fp in self.selected_files:
            fname = os.path.basename(fp)
            row = ctk.CTkFrame(self.file_list_frame, corner_radius=0, height=44)
            row.pack(fill="x", padx=0, pady=(0, 1))
            row.configure(fg_color=FORK_BG)
            row.configure(cursor="hand2")
            row.bind("<Button-1>", lambda e, f=fp: self._on_file_click(f))
            ctk.CTkLabel(row, text=f"  📄 {fname}", font=ctk.CTkFont(size=13), anchor="w").pack(side="left", fill="x", expand=True, padx=12, pady=10)
            ctk.CTkLabel(row, text=fp, font=ctk.CTkFont(size=11), text_color=FORK_TEXT_LIGHT, anchor="e").pack(side="right", fill="x", expand=True, padx=(0, 12), pady=10)

    def _on_file_click(self, file_path):
        """Klikniecie na plik — wyczysc podglad i zaladuj wybrany plik."""
        self.preview_panel.clear()
        self.preview_panel.add_pages_from_file(file_path)

    def _update_ui_texts(self):
        """Update UI when mode changes."""
        t = TRANSLATIONS[self.current_language]
        self.process_btn.configure(text=t["process_btn_encrypted"] if not self.decrypt_mode else t["process_btn_decrypted"])

        if self.decrypt_mode:
            self.pwd_label.pack_forget()
            self.pwd_entry.pack_forget()
            self.show_pwd_btn.pack_forget()
            self.status_label.configure(text=t["password_prompt_decryption"])
        else:
            self.pwd_label.pack(side="left", padx=(0, 12))
            self.pwd_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))
            self.show_pwd_btn.pack(side="left")
            self.status_label.configure(text="")

    def _on_lang_select(self, value=None):
        """Handle language selection ONLY from user interaction."""
        val = self.lang_combo.get()
        new_lang = "pl" if "Polski" in val else "en"
        if new_lang != self.current_language:
            self.current_language = new_lang
            self._update_language()

    def _on_checkbox(self, event=None):
        self.decrypt_mode = self.decrypt_var.get()
        self._set_sidebar_active(self.decrypt_mode)
        self._update_ui_texts()

    def _toggle_pwd(self, event):
        show = self.pwd_entry.cget("show")
        self.pwd_entry.configure(show="" if show == "•" else "•")
        self.show_pwd_btn.configure(text="🔒" if show == "•" else "👁")

    def browse_files(self, event=None):
        files = filedialog.askopenfilenames(title="Open Files", filetypes=[("PDF Files", "*.pdf")])
        if files:
            self.selected_files = list(files)
            self._refresh_file_list()
            self.preview_panel.clear()
            for f in files:
                self.preview_panel.add_pages_from_file(f)

    def clear_files(self, event=None):
        self.selected_files = []
        self._refresh_file_list()
        self.preview_panel.clear()
        self.status_label.configure(text="", text_color=FORK_TEXT_LIGHT)

    def process_files(self, event=None):
        if not self.selected_files:
            messagebox.showwarning(TRANSLATIONS[self.current_language]["error_no_files_selected"], "")
            return

        decrypt_mode = self.decrypt_var.get()
        password = self.pwd_entry.get().strip()

        if not decrypt_mode:
            if len(password) < 6:
                messagebox.showwarning("Error", TRANSLATIONS[self.current_language]["password_min_chars_error"])
                return

        save_dir = filedialog.askdirectory(title=TRANSLATIONS[self.current_language]["save_dir_title"])
        if not save_dir:
            return

        self.browse_btn.configure(state="disabled")
        self.process_btn.configure(state="disabled")

        success = 0
        errors = 0
        lang = self.current_language

        for idx, inp in enumerate(self.selected_files, 1):
            if not inp.lower().endswith(".pdf"):
                continue
            base = os.path.splitext(os.path.basename(inp))[0]
            ext = os.path.splitext(inp)[1].lower()
            suffix = "_decrypted" if decrypt_mode else "_encrypted"
            out = os.path.join(save_dir, f"{base}{suffix}{idx}{ext}")
            try:
                self.status_label.configure(text=TRANSLATIONS[lang]["status_processing"].format(name=os.path.basename(inp)), text_color=FORK_BLUE)
                if decrypt_mode:
                    self.decrypt_pdf(inp, out)
                else:
                    self.encrypt_pdf(inp, out, password, self.preview_panel)
                success += 1
            except Exception as e:
                errors += 1
                messagebox.critical("Error", TRANSLATIONS[lang]["error_decrypt_file"].format(file=inp, error=str(e)))
                continue

        self.browse_btn.configure(state="normal")
        self.process_btn.configure(state="normal")

        if errors == 0:
            self.status_label.configure(text=TRANSLATIONS[lang]["status_done"].format(count=success), text_color=FORK_GREEN)
        else:
            self.status_label.configure(text=TRANSLATIONS[lang]["status_error"].format(done=success, errors=errors), text_color=FORK_RED)

        messagebox.information("Done", "")

    def encrypt_pdf(self, inp, out, pwd, preview_panel=None):
        r = PdfReader(inp)
        w = PdfWriter()
        num_pages = len(r.pages)

        if preview_panel and HAS_FITZ:
            doc = fitz.open(inp)
            for page_idx in range(num_pages):
                if not preview_panel.is_page_checked(inp, page_idx):
                    continue
                page = doc[page_idx]
                rotation = preview_panel.get_page_rotation(inp, page_idx)
                if rotation:
                    page.rotate = rotation
                w.add_page(page)
            doc.close()
        else:
            for p in r.pages:
                w.add_page(p)

        w.encrypt(pwd)
        with open(out, "wb") as f:
            w.write(f)

    def decrypt_pdf(self, inp, out):
        r = PdfReader(inp)
        if not r.is_encrypted:
            w = PdfWriter()
            for p in r.pages:
                w.add_page(p)
            with open(out, "wb") as f:
                w.write(f)
            return
        while True:
            pwd = ctk.CTkInputDialog(text=TRANSLATIONS[self.current_language]["password_prompt_decryption"], title="Enter password").get_input()
            if pwd is None:
                raise ValueError(TRANSLATIONS[self.current_language]["decryption_cancelled_error"])
            if r.decrypt(pwd) == 0:
                messagebox.critical("Error", TRANSLATIONS[self.current_language]["wrong_password_error"])
            else:
                break
        w = PdfWriter()
        for p in r.pages:
            w.add_page(p)
        with open(out, "wb") as f:
            w.write(f)

    def show_about(self, event=None):
        lang = self.current_language
        t = TRANSLATIONS[lang]
        if lang == "pl":
            msg = f"""{t['title']}
{t['version_bar']} | {t['author_bar']}

Funkcjonalnosci:
• Szyfrowanie PDF hasłem (AES)
• Deszyfrowanie chronionych dokumentow
• Obsługa wielu plików naraz
• Dwujęzyczne interfejsie (PL/EN)

Krotkiie skróty:
Ctrl+O — Otwórz pliki
Ctrl+D — Wyczysc liste
Ctrl+Enter — Przetwarzaj"""
        else:
            msg = f"""{t['title']}
{t['version_bar']} | {t['author_bar']}

Features:
• PDF encryption with password (AES)
• Decrypt password-protected documents
• Batch processing of multiple files
• Bilingual interface (PL/EN)

Keyboard shortcuts:
Ctrl+O — Open files
Ctrl+D — Clear file list
Ctrl+Enter — Process files"""
        messagebox.showinfo(t["about_title"], msg)


def main():
    global app
    app = EncryptorApp()
    app.mainloop()


if __name__ == "__main__":
    main()
