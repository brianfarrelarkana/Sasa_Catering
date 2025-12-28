from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QTableWidget, QTableWidgetItem,
    QHeaderView, QPushButton, QHBoxLayout, QMessageBox, QLineEdit,
    QGroupBox, QFormLayout, QDateEdit, QDialog, QDialogButtonBox,
    QFileDialog, QSpinBox
)
from PySide6.QtGui import QIntValidator
from PySide6.QtCore import Qt, QDate, Signal
import pandas as pd
import json, os
from encrypt_file import encrypt_file, decrypt_file

class UpdateDialog(QDialog):
    def __init__(self, data, is_dark):
        super().__init__()
        self.setWindowTitle("Update Data Pesanan")
        self.setMinimumWidth(420)

        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setAutoFillBackground(True)

        if is_dark:
            self.setStyleSheet("""
                QDialog { background: #1e1e1e; }
                QLabel { color: #ffffff; }
                QLineEdit, QDateEdit {
                    background: #2b2b2b;
                    color: #ffffff;
                    border: 1px solid #555;
                    border-radius: 6px;
                    padding: 6px;
                }
                QPushButton {
                    background: #2e2e2e;
                    color: white;
                    border-radius: 6px;
                    padding: 6px 14px;
                }
                QPushButton:hover { background: #3a3a3a; }
            """)
        else:
            self.setStyleSheet("""
                QDialog { background: #ffffff; }
                QLabel { color: #000000; }
                QLineEdit, QDateEdit {
                    background: #ffffff;
                    color: #000000;
                    border: 1px solid #ccc;
                    border-radius: 6px;
                    padding: 6px;
                }
                QPushButton {
                    background: #eaeaea;
                    color: #000000;
                    border-radius: 6px;
                    padding: 6px 14px;
                }
                QPushButton:hover { background: #dcdcdc; }
            """)

        layout = QFormLayout(self)

        self.tgl_pesan = QDateEdit()
        self.tgl_pesan.setCalendarPopup(True)
        self.tgl_pesan.setDate(QDate.fromString(data[0], "dd-MM-yyyy"))

        self.nama_produk = QLineEdit(data[1])
        self.harga = QLineEdit(str(data[2]))
        self.harga.setValidator(QIntValidator(0, 999999999))

        self.jumlah_beli = QLineEdit(str(data[3]))
        self.jumlah_beli.setValidator(QIntValidator(0, 999999999))

        layout.addRow("Tanggal Pemesanan:", self.tgl_pesan)
        layout.addRow("Nama Produk:", self.nama_produk)
        layout.addRow("Harga Satuan (Rp):", self.harga)
        layout.addRow("Jumlah Pembelian:", self.jumlah_beli)

        self.buttons = QDialogButtonBox(QDialogButtonBox.Save | QDialogButtonBox.Cancel)
        layout.addRow(self.buttons)

        self.buttons.button(QDialogButtonBox.Save).clicked.connect(self.save_and_confirm)
        self.buttons.rejected.connect(self.reject)

    def save_and_confirm(self):
        nama_produk = self.nama_produk.text().strip()
        harga = int(self.harga.text())
        jumlah_beli = int(self.jumlah_beli.text())

        if not all([nama_produk, harga, jumlah_beli]):
            msg = QMessageBox(self)
            msg.setWindowTitle("Peringatan")
            msg.setText("Mohon isi semua field!")
            msg.setIcon(QMessageBox.Warning)
            msg.exec()
            return

        msg = QMessageBox(self)
        msg.setWindowTitle("Berhasil")
        msg.setText("Data berhasil diedit")
        msg.setIcon(QMessageBox.Information)
        msg.setStandardButtons(QMessageBox.Ok)
        msg.exec()

        self.accept()

    def get_data(self):
        return [
            self.tgl_pesan.date().toString("dd-MM-yyyy"),
            self.nama_produk.text().strip(),
            int(self.harga.text()),
            int(self.jumlah_beli.text()),
        ]

class BulkDeleteDialog(QDialog):
    def __init__(self, max_row, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Bulk Delete Data")
        self.setFixedWidth(300)

        layout = QVBoxLayout(self)

        layout.addWidget(QLabel("Hapus data dari nomor:"))

        self.start_spin = QSpinBox()
        self.start_spin.setRange(1, max_row)
        layout.addWidget(self.start_spin)

        layout.addWidget(QLabel("Sampai nomor:"))

        self.end_spin = QSpinBox()
        self.end_spin.setRange(1, max_row)
        layout.addWidget(self.end_spin)

        btn_layout = QHBoxLayout()

        self.delete_btn = QPushButton("Hapus")
        self.back_btn = QPushButton("Kembali")

        self.delete_btn.clicked.connect(self.accept)
        self.back_btn.clicked.connect(self.reject)

        btn_layout.addWidget(self.delete_btn)
        btn_layout.addWidget(self.back_btn)

        layout.addLayout(btn_layout)

class RawDataTab(QWidget):
    data_changed = Signal()
    def __init__(self):
        super().__init__()
        self.data = []
        self.is_dark = False

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 12, 20, 12)
        layout.setSpacing(12)

        title = QLabel("Input Data Pesanan")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("font-size:18px; font-weight:bold;")
        layout.addWidget(title)

        self.form_card = QGroupBox()
        self.form_card.setObjectName("FormCard")
        form_layout = QFormLayout(self.form_card)

        top_button_row = QHBoxLayout()
        top_button_row.addStretch()

        self.btn_import = QPushButton("Import Data")
        self.btn_import.setStyleSheet(f"""
            QPushButton {{
                background:#6c9e3f;
                color:white;
                padding:6px;
                border-radius:6px;
            }}
            QPushButton:hover {{
                background:#8bcc50;
            }}
            """)
        
        self.btn_export = QPushButton("Export Data")
        self.btn_export.setStyleSheet(f"""
            QPushButton {{
                background:#3f7aae;
                color:white;
                padding:6px;
                border-radius:6px;
            }}
            QPushButton:hover {{
                background:#428ac9;
            }}
            """)
        
        self.btn_bulk_delete = QPushButton("Bulk Delete")
        self.btn_bulk_delete.setStyleSheet(f"""
            QPushButton {{
                background:#d32f2f;
                color:white;
                padding:6px;
                border-radius:6px;
            }}
            QPushButton:hover {{
                background:#b71c1c;
            }}
            """)
        
        top_button_row.addWidget(self.btn_import)
        top_button_row.addWidget(self.btn_export)
        top_button_row.addWidget(self.btn_bulk_delete)

        form_layout.addRow(top_button_row)

        self.tgl_pesan = QDateEdit()
        self.tgl_pesan.setCalendarPopup(True)
        self.tgl_pesan.setDate(QDate.currentDate())

        self.nama_produk = QLineEdit()
        self.harga = QLineEdit()
        self.harga.setValidator(QIntValidator())
        self.jumlah_beli = QLineEdit()
        self.jumlah_beli.setValidator(QIntValidator())

        form_layout.addRow("Tanggal Pemesanan:", self.tgl_pesan)
        form_layout.addRow("Nama Produk:", self.nama_produk)
        form_layout.addRow("Harga Satuan (Rp):", self.harga)
        form_layout.addRow("Jumlah Pembelian:", self.jumlah_beli)

        btn_row = QHBoxLayout()

        self.btn_simpan = QPushButton("Simpan Data")
        self.btn_simpan.setStyleSheet(f"""
            QPushButton {{
                background:#3791eb;
                color:white;
                padding:6px 14px;
                border-radius:6px;
                font-weight:bold;
            }}
            QPushButton:hover {{
                background:#2f7fd3;
            }}
            """)
        
        self.btn_reset = QPushButton("Reset Form")
        self.btn_reset.setStyleSheet("""
            QPushButton {
                background:#cfcfcf;
                color:black;
                padding:6px 14px;
                border-radius:6px;
            }
            QPushButton:hover {
                background:#bdbdbd;
            }
            """)
        
        btn_row.addWidget(self.btn_simpan)
        btn_row.addWidget(self.btn_reset)
        form_layout.addRow(btn_row)

        layout.addWidget(self.form_card)

        self.btn_simpan.clicked.connect(self.save_data)
        self.btn_reset.clicked.connect(self.reset_form)

        self.btn_import.clicked.connect(self.import_data)
        self.btn_export.clicked.connect(self.export_data)
        self.btn_bulk_delete.clicked.connect(self.bulk_delete_data)

        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(["No", "Tanggal", "Nama Produk", "Harga", "Jumlah", "Aksi"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.verticalHeader().setVisible(False)
        self.table.setCornerButtonEnabled(False)

        layout.addWidget(self.table)
        self.load_data_from_json()
        self.notify_change()
        try:
            self.data_changed.emit()
        except Exception:
            pass
        
    def set_theme(self, is_dark):
        self.is_dark = is_dark

    def import_data(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Import Data Pesanan",
            "",
            "Data Files (*.csv *.xlsx *.xls)"
        )

        if not file_path:
            return

        try:
            if file_path.endswith(".csv"):
                df = pd.read_csv(file_path)
            else:
                df = pd.read_excel(file_path)

            required_cols = ["tgl_pesan", "nama_produk", "harga", "jumlah_beli"]
            if not all(col in df.columns for col in required_cols):
                QMessageBox.warning(
                    self,
                    "Format Salah",
                    "File harus memiliki kolom: tgl_pesan, nama_produk, harga, jumlah_beli"
                )
                return

            df["nama_produk"] = df["nama_produk"].astype(str)

            df["harga"] = pd.to_numeric(df["harga"], errors="coerce").fillna(0)
            df["jumlah_beli"] = pd.to_numeric(df["jumlah_beli"], errors="coerce").fillna(0)

            df["tgl_pesan"] = pd.to_datetime(df["tgl_pesan"], format="%d-%m-%Y", errors="coerce")
            df = df.dropna(subset=["tgl_pesan"])

            df["tgl_pesan"] = df["tgl_pesan"].dt.strftime("%d-%m-%Y")
            self.data = df.values.tolist()
            self.refresh_table()
            self.save_data_to_json()
            self.notify_change()

            try:
                self.data_changed.emit()
            except Exception:
                pass

            QMessageBox.information(self, "Berhasil", "Data berhasil diimpor!")

        except Exception as e:
            QMessageBox.critical(self, "Error", f"Gagal mengimpor data:\n{e}")

    def export_data(self):
        if not self.data:
            QMessageBox.warning(self, "Kosong", "Tidak ada data untuk diekspor!")
            return

        file_path, selected_filter = QFileDialog.getSaveFileName(
            self,
            "Export Data Pesanan",
            "",
            "CSV Files (*.csv);;Excel Files (*.xlsx)"
        )

        if not file_path:
            return

        df = self.get_dataframe()

        try:
            if "csv" in selected_filter.lower() or file_path.endswith(".csv"):
                if not file_path.endswith(".csv"):
                    file_path += ".csv"
                df.to_csv(file_path, index=False)

            else:
                if not file_path.endswith(".xlsx"):
                    file_path += ".xlsx"
                df.to_excel(file_path, index=False)

            QMessageBox.information(self, "Berhasil", "Data berhasil diekspor!")

        except Exception as e:
            QMessageBox.critical(self, "Error", f"Gagal mengekspor data:\n{e}")

    def bulk_delete_data(self):
        total_row = len(self.data)

        if total_row == 0:
            QMessageBox.information(self, "Info", "Tidak ada data untuk dihapus.")
            return

        dialog = BulkDeleteDialog(total_row, self)
        if dialog.exec():
            start = dialog.start_spin.value()
            end = dialog.end_spin.value()

            if start > end:
                QMessageBox.warning(self, "Error", "Nomor awal tidak boleh lebih besar.")
                return

            self.confirm_bulk_delete(start, end)

    def confirm_bulk_delete(self, start, end):
        reply = QMessageBox.warning(
            self,
            "Konfirmasi Hapus",
            f"Data nomor {start} sampai {end} akan dihapus.\n\nApakah Anda yakin?",
            QMessageBox.Yes | QMessageBox.Cancel
        )

        if reply == QMessageBox.Yes:
            self.execute_bulk_delete(start, end)

    def execute_bulk_delete(self, start, end):
        del self.data[start - 1:end]

        self.refresh_table()
        self.data_changed.emit()

        QMessageBox.information(
            self,
            "Berhasil",
            f"Data nomor {start} sampai {end} berhasil dihapus."
        )

    def load_data_from_json(self):
        file_path = "raw_data.json"
        if not os.path.exists(file_path):
            return

        try:
            decrypted_bytes = decrypt_file(file_path)
            self.data = json.loads(decrypted_bytes.decode("utf-8"))
            self.refresh_table()
            self.notify_change()
            try:
                self.data_changed.emit()
            except Exception:
                pass
        except Exception as e:
            print("Gagal memuat JSON:", e)

    def save_data_to_json(self):
        file_path = "raw_data.json"
        try:
            with open(file_path, "w", encoding="utf-8") as f:
                json.dump(self.data, f, indent=4, ensure_ascii=False)
            encrypt_file(file_path)
        except Exception as e:
            print("Gagal menyimpan JSON:", e)

    def save_data(self):
        tgl_pesan = self.tgl_pesan.date().toString("dd-MM-yyyy")
        nama_produk = self.nama_produk.text().strip()
        harga = int(self.harga.text())
        jumlah_beli = int(self.jumlah_beli.text())

        if not all([nama_produk, harga, jumlah_beli]):
            msg = QMessageBox(self)
            msg.setWindowTitle("Peringatan")
            msg.setText("Mohon isi semua field!")
            msg.setIcon(QMessageBox.Warning)
            msg.exec()
            return

        self.data.append([tgl_pesan, nama_produk, int(harga), int(jumlah_beli)])
        self.save_data_to_json()
        self.refresh_table()
        self.reset_form()

        self.notify_change()
        try:
            self.data_changed.emit()
        except Exception:
            pass

    def reset_form(self):
        self.tgl_pesan.setDate(QDate.currentDate())
        self.nama_produk.clear()
        self.harga.clear()
        self.jumlah_beli.clear()

    def refresh_table(self):
        self.table.setRowCount(len(self.data))
        for i, row in enumerate(self.data):
            self.table.setItem(i, 0, QTableWidgetItem(str(i+1)))
            self.table.setItem(i, 1, QTableWidgetItem(row[0]))
            self.table.setItem(i, 2, QTableWidgetItem(row[1]))
            harga_rp = f"Rp {row[2]:,}".replace(",", ".")
            self.table.setItem(i, 3, QTableWidgetItem(harga_rp))
            self.table.setItem(i, 4, QTableWidgetItem(str(row[3])))

            action = QWidget()
            h = QHBoxLayout(action)
            h.setContentsMargins(2,2,2,2)

            btn_update = QPushButton("✏️")
            btn_update.setFixedSize(28, 28)
            btn_update.setStyleSheet(f"""
                QPushButton {{
                    background:#efdd07;
                    border:none;
                    border-radius:6px;
                }}
                QPushButton:hover {{
                    background:#dccb05;
                }}
            """)
            btn_update.clicked.connect(lambda _, r=i: self.update_row(r))

            btn_delete = QPushButton("🗑️")
            btn_delete.setFixedSize(28, 28)
            btn_delete.setStyleSheet(f"""
                QPushButton {{
                    background:#e12225;
                    border:none;
                    border-radius:6px;
                    color:white;
                }}
                QPushButton:hover {{
                    background:#c31d1f;
                }}
            """)
            btn_delete.clicked.connect(lambda _, r=i: self.delete_row(r))

            h.addWidget(btn_update)
            h.addWidget(btn_delete)

            self.table.setCellWidget(i, 5, action)

    def update_row(self, index):
        dialog = UpdateDialog(self.data[index], is_dark=self.is_dark)

        if dialog.exec() == QDialog.Accepted:
            self.data[index] = dialog.get_data()
            self.save_data_to_json()
            self.refresh_table()
            self.notify_change()
            try:
                self.data_changed.emit()
            except Exception:
                pass

    def delete_row(self, index):
        msg = QMessageBox(self)
        msg.setWindowTitle("Konfirmasi Hapus")
        msg.setText("Apakah Anda yakin ingin menghapus data ini?")
        msg.setIcon(QMessageBox.Question)
        msg.setStandardButtons(QMessageBox.Yes | QMessageBox.No)

        if msg.exec() == QMessageBox.Yes:
            del self.data[index]
            self.save_data_to_json()
            self.refresh_table()
            self.notify_change()
            try:
                self.data_changed.emit()
            except Exception:
                pass

    def get_dataframe(self):
        import pandas as pd

        if not self.data:
            return pd.DataFrame(columns=["tgl_pesan", "nama_produk", "harga", "jumlah_beli"])

        df = pd.DataFrame(self.data, columns=["tgl_pesan", "nama_produk", "harga", "jumlah_beli"])

        df["harga"] = pd.to_numeric(df["harga"], errors="coerce").fillna(0).astype(int)
        df["jumlah_beli"] = pd.to_numeric(df["jumlah_beli"], errors="coerce").fillna(0).astype(int)
        df["tgl_pesan"] = pd.to_datetime(df["tgl_pesan"], format="%d-%m-%Y", errors="coerce")

        return df

    def notify_change(self):
        parent = self.parentWidget()
        while parent is not None:
            if hasattr(parent, "total_omzet_tab"):
                try:
                    parent.total_omzet_tab.refresh_data()
                except:
                    pass
                break
            parent = parent.parentWidget()
        try:
            self.data_changed.emit()
        except:
            pass