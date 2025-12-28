from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QComboBox,
    QTableWidgetItem, QHBoxLayout,
    QHeaderView, QFrame, QTableWidget,
    QPushButton, QFileDialog, QMessageBox, QSizePolicy
)
from PySide6.QtCore import Qt
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from omzet_summary_table import generate_summary_table
from datetime import datetime
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
import calendar
import mplcursors

class TotalOmzetTab(QWidget):
    def __init__(self, raw_tab, parent=None):
        super().__init__()
        self.raw_tab = raw_tab
        self.current_produk = None
        self.graph_canvas = None
        self.current_bulan = pd.Timestamp.now().month
        self.current_tahun1 = pd.Timestamp.now().year - 1
        self.current_tahun2 = pd.Timestamp.now().year
        self.raw_tab.data_changed.connect(self.refresh_view)
        self.is_refreshing = False
        self.init_ui()

    def init_ui(self):
        self.dataframe = pd.DataFrame(self.raw_tab.data, columns=[
            "tgl_pesan", "nama_produk", "harga", "jumlah_beli"
        ])
        self.dataframe["harga"] = pd.to_numeric(self.dataframe["harga"], errors="coerce").fillna(0)
        self.dataframe["jumlah_beli"] = pd.to_numeric(self.dataframe["jumlah_beli"], errors="coerce").fillna(0)


        self.dataframe["tgl_pesan"] = pd.to_datetime(self.dataframe["tgl_pesan"], errors="coerce")
        self.dataframe = self.dataframe.dropna(subset=["tgl_pesan"])

        self.dataframe["tahun"] = self.dataframe["tgl_pesan"].dt.year
        self.dataframe["bulan"] = self.dataframe["tgl_pesan"].dt.month

        main_layout = QVBoxLayout(self)

        title_label = QLabel("Ringkasan Penjualan Sasa Catering", self)
        title_label.setStyleSheet("font-size: 18px; font-weight: bold;")
        main_layout.addWidget(title_label)

        dropdown_layout = QHBoxLayout()

        self.produk_combo = QComboBox()
        produk_list = sorted(self.dataframe['nama_produk'].dropna().unique().tolist())
        self.produk_combo.addItem("Semua Produk")
        self.produk_combo.addItems(produk_list)
        self.produk_combo.currentIndexChanged.connect(self.refresh_view)
        dropdown_layout.addWidget(QLabel("Pilih Produk:"))
        dropdown_layout.addWidget(self.produk_combo)

        self.bulan1_combo = QComboBox()
        self.bulan2_combo = QComboBox()
        self.bulan_map = {i: calendar.month_name[i] for i in range(1, 13)}
        self.nama_bulan_id = {
            1: "Jan", 2: "Feb", 3: "Mar", 4: "Apr", 5: "Mei", 6: "Jun",
            7: "Jul", 8: "Agu", 9: "Sep", 10: "Okt", 11: "Nov", 12: "Des"
        }
        self.urutan_bulan = list(self.nama_bulan_id.values())

        for b in range(1, 13):
            self.bulan1_combo.addItem(self.bulan_map[b], b)
            self.bulan2_combo.addItem(self.bulan_map[b], b)
        self.bulan1_combo.setCurrentIndex(self.current_bulan - 1)
        self.bulan2_combo.setCurrentIndex(self.current_bulan - 1)
        self.bulan1_combo.currentIndexChanged.connect(self.refresh_view)
        self.bulan2_combo.currentIndexChanged.connect(self.refresh_view)
        dropdown_layout.addWidget(QLabel("Bulan 1:"))
        dropdown_layout.addWidget(self.bulan1_combo)
        dropdown_layout.addWidget(QLabel("Bulan 2:"))
        dropdown_layout.addWidget(self.bulan2_combo)

        self.tahun1_combo = QComboBox()
        self.tahun2_combo = QComboBox()
        tahun_list = sorted(self.dataframe['tahun'].dropna().unique().astype(int).tolist())
        for t in tahun_list:
            self.tahun1_combo.addItem(str(t), t)
            self.tahun2_combo.addItem(str(t), t)
        self.tahun1_combo.setCurrentText(str(self.current_tahun1))
        self.tahun2_combo.setCurrentText(str(self.current_tahun2))
        self.tahun1_combo.currentIndexChanged.connect(self.refresh_view)
        self.tahun2_combo.currentIndexChanged.connect(self.refresh_view)
        dropdown_layout.addWidget(QLabel("Tahun 1:"))
        dropdown_layout.addWidget(self.tahun1_combo)
        dropdown_layout.addWidget(QLabel("Tahun 2:"))
        dropdown_layout.addWidget(self.tahun2_combo)

        main_layout.addLayout(dropdown_layout)

        self.graph_container = QFrame()
        self.graph_container.setLayout(QVBoxLayout())


        self.graph_table_label = QLabel("Tabel Total Omzet Produk")
        self.graph_table_label.setStyleSheet("font-weight: bold; font-size: 14px;")
        self.graph_table = QTableWidget()

        self.top5_table_label = QLabel("Tabel Top 5 Produk")
        self.top5_table_label.setStyleSheet("font-weight: bold; font-size: 14px;")
        self.top5_table = QTableWidget()
        
        self.summary_table_label = QLabel("Tabel Ringkasan Produk")
        self.summary_table_label.setStyleSheet("font-weight: bold; font-size: 14px;")
        self.summary_table = QTableWidget()

        graph_table_layout = QVBoxLayout()
        graph_table_layout.addWidget(self.graph_table_label)
        graph_table_layout.addWidget(self.graph_table)

        top5_table_layout = QVBoxLayout()
        top5_table_layout.addWidget(self.top5_table_label)
        top5_table_layout.addWidget(self.top5_table)

        graph_and_tables_layout = QHBoxLayout()
        graph_and_tables_layout.addWidget(self.graph_container, stretch=3)
        self.graph_container.setSizePolicy(
            QSizePolicy.Expanding,
            QSizePolicy.Expanding
        )
        graph_and_tables_layout.addLayout(graph_table_layout, stretch=1)
        graph_and_tables_layout.addLayout(top5_table_layout, stretch=1)

        main_layout.addLayout(graph_and_tables_layout)

        btn_row = QHBoxLayout()
        btn_row.addStretch()

        self.btn_export_summary = QPushButton("Export Summary")
        self.btn_export_summary.setStyleSheet(f"""
            QPushButton {{
                background-color: #3f7aae;
                color: white;
                padding: 6px 14px;
                border-radius: 8px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background-color: #428ac9;
            }}
        """)
        self.btn_export_summary.setObjectName("BtnExportSummary")
        self.btn_export_summary.setFixedWidth(150)
        self.btn_export_summary.clicked.connect(self.export_summary)

        btn_row.addWidget(self.btn_export_summary)

        main_layout.addLayout(btn_row)

        summary_header_layout = QHBoxLayout()
        summary_header_layout.addWidget(self.summary_table_label)
        summary_header_layout.addStretch()
        summary_header_layout.addWidget(self.btn_export_summary)

        main_layout.addLayout(summary_header_layout)

        main_layout.addWidget(self.summary_table)
        self.summary_table.setSizePolicy(
            QSizePolicy.Expanding,
            QSizePolicy.Fixed
        )
        self.summary_table.setMaximumHeight(260)
        self.summary_table.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.summary_table.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)


        self.refresh_view()

        self.graph_table.setStyleSheet("QHeaderView::section { font-weight: bold; }")
        self.top5_table.setStyleSheet("QHeaderView::section { font-weight: bold; }")
        self.summary_table.setStyleSheet("QHeaderView::section { font-weight: bold; }")

    def reload_data(self):
        self.dataframe = pd.DataFrame(self.raw_tab.data, columns=[
            "tgl_pesan", "nama_produk", "harga", "jumlah_beli"
        ])
        self.dataframe["harga"] = pd.to_numeric(self.dataframe["harga"], errors="coerce").fillna(0)
        self.dataframe["jumlah_beli"] = pd.to_numeric(self.dataframe["jumlah_beli"], errors="coerce").fillna(0)
        self.dataframe["tgl_pesan"] = pd.to_datetime(self.dataframe["tgl_pesan"], errors="coerce")
        self.dataframe = self.dataframe.dropna(subset=["tgl_pesan"])

        self.dataframe["tahun"] = self.dataframe["tgl_pesan"].dt.year
        self.dataframe["bulan"] = self.dataframe["tgl_pesan"].dt.month

    def reload_dropdowns(self):
        current_produk = self.produk_combo.currentText()
        current_tahun1 = self.tahun1_combo.currentData()
        current_tahun2 = self.tahun2_combo.currentData()

        produk_list = sorted(self.dataframe['nama_produk'].dropna().unique().tolist())

        self.produk_combo.blockSignals(True)
        self.produk_combo.clear()
        self.produk_combo.addItem("Semua Produk")
        self.produk_combo.addItems(produk_list)
        self.produk_combo.blockSignals(False)

        if current_produk in produk_list:
            self.produk_combo.setCurrentText(current_produk)
        else:
            self.produk_combo.setCurrentIndex(0)

        tahun_list = sorted(self.dataframe['tahun'].dropna().unique().astype(int).tolist    ())

        self.tahun1_combo.blockSignals(True)
        self.tahun2_combo.blockSignals(True)
        self.tahun1_combo.clear()
        self.tahun2_combo.clear()
        for t in tahun_list:
            self.tahun1_combo.addItem(str(t), t)
            self.tahun2_combo.addItem(str(t), t)
        self.tahun1_combo.blockSignals(False)
        self.tahun2_combo.blockSignals(False)

        if current_tahun1 in tahun_list:
            self.tahun1_combo.setCurrentText(str(current_tahun1))
        if current_tahun2 in tahun_list:
            self.tahun2_combo.setCurrentText(str(current_tahun2))

    def reload_month_dropdowns(self):
        tahun1 = self.tahun1_combo.currentData()
        tahun2 = self.tahun2_combo.currentData()

        bulan_tahun1 = sorted(self.dataframe[self.dataframe["tahun"] == tahun1]["bulan"].unique().tolist())
        bulan_tahun2 = sorted(self.dataframe[self.dataframe["tahun"] == tahun2]["bulan"].unique().tolist())

        sel1 = self.bulan1_combo.currentData()
        sel2 = self.bulan2_combo.currentData()

        self.bulan1_combo.blockSignals(True)
        self.bulan1_combo.clear()
        for b in bulan_tahun1:
            self.bulan1_combo.addItem(self.bulan_map[b], b)
        self.bulan1_combo.blockSignals(False)

        if sel1 in bulan_tahun1:
            self.bulan1_combo.setCurrentIndex(bulan_tahun1.index(sel1))

        self.bulan2_combo.blockSignals(True)
        self.bulan2_combo.clear()
        for b in bulan_tahun2:
            self.bulan2_combo.addItem(self.bulan_map[b], b)
        self.bulan2_combo.blockSignals(False)

        if sel2 in bulan_tahun2:
            self.bulan2_combo.setCurrentIndex(bulan_tahun2.index(sel2))

    def refresh_view(self):
        if self.is_refreshing:
            return
        
        self.is_refreshing = True
        try:
            self.reload_data()
            self.reload_dropdowns()
            self.reload_month_dropdowns()
            produk = self.produk_combo.currentText()
            title_suffix = "Semua Produk"
            if produk == "Semua Produk":
                produk = None
            else:
                title_suffix = produk

            self.graph_table_label.setText(f"Tabel Total Omzet Produk ({title_suffix})")
            self.summary_table_label.setText(f"Tabel Ringkasan Produk ({title_suffix})")

            bulan1 = self.bulan1_combo.currentData()
            bulan2 = self.bulan2_combo.currentData()
            tahun1 = self.tahun1_combo.currentData()
            tahun2 = self.tahun2_combo.currentData()

            now = datetime.now()
            if tahun2 is None and tahun1 is None:
                tahun2 = now.year
                tahun1 = now.year - 1
            elif tahun1 is None:
                tahun1 = (tahun2 - 1) if isinstance(tahun2, int) else now.year - 1
            elif tahun2 is None:
                tahun2 = (tahun1 + 1) if isinstance(tahun1, int) else now.year

            if bulan1 is None and bulan2 is None:
                bulan1 = now.month
                bulan2 = now.month
            elif bulan1 is None:
                bulan1 = bulan2
            elif bulan2 is None:
                bulan2 = bulan1

            summary_df, _ = generate_summary_table(
                self.dataframe,
                produk_filter=produk,
                bulan1=bulan1,
                bulan2=bulan2,
                tahun1=tahun1,
                tahun2=tahun2,
                return_filtered=True
            )

            self.summary_table.clear()
            self.summary_table.setRowCount(len(summary_df))
            self.summary_table.setColumnCount(len(summary_df.columns))
            self.summary_table.setHorizontalHeaderLabels(summary_df.columns.astype(str).tolist())
            self.summary_table.verticalHeader().setVisible(False)

            for i in range(len(summary_df)):
                for j in range(len(summary_df.columns)):
                    self.summary_table.setItem(i, j, QTableWidgetItem(str(summary_df.iat[i, j])))

            self.update_graph()
            self.update_top5_table(self.dataframe, tahun2)

            header = self.summary_table.horizontalHeader()
            for col in range(self.summary_table.columnCount()):
                if col == 0:
                    header.setSectionResizeMode(col, QHeaderView.Fixed)
                    self.summary_table.setColumnWidth(col, 40)
                elif col == 1:
                    header.setSectionResizeMode(col, QHeaderView.Stretch)
                else:
                    header.setSectionResizeMode(col, QHeaderView.ResizeToContents)

            for i in range(len(summary_df)):
                row_values = summary_df.iloc[i]
                if any("SUBTOTAL" in str(v).upper() for v in row_values):
                    for j in range(len(summary_df.columns)):
                        item = self.summary_table.item(i, j)
                        if item:
                            font = item.font()
                            font.setBold(True)
                            item.setFont(font)
            return summary_df
        finally:
            self.is_refreshing = False

    def update_graph(self):
        if self.graph_canvas:
            self.graph_container.layout().removeWidget(self.graph_canvas)
            self.graph_canvas.setParent(None)
            self.graph_canvas.deleteLater()
            self.graph_canvas = None

        produk = self.produk_combo.currentText()
        if produk == "Semua Produk":
            produk = None

        tahun1 = self.tahun1_combo.currentData()
        tahun2 = self.tahun2_combo.currentData()

        tahun_now = datetime.now().year

        if tahun1 is None and tahun2 is None:
            tahun2 = tahun_now
            tahun1 = tahun_now - 1
        elif tahun1 is None:
            tahun1 = tahun2 - 1
        elif tahun2 is None:
            tahun2 = tahun1 + 1

        df_plot = self.dataframe.copy()
        df_plot["tgl_pesan"] = pd.to_datetime(df_plot["tgl_pesan"], errors="coerce")
        df_plot = df_plot.dropna(subset=["tgl_pesan"])
        df_plot = df_plot[df_plot["tahun"].isin([tahun1, tahun2])]

        if produk:
            df_plot = df_plot[df_plot["nama_produk"] == produk]
            title = f"Omzet Bulanan Produk: {produk}"
        else:
            title = "Total Omzet Bulanan Semua Produk"

        df_plot["bulan"] = df_plot["tgl_pesan"].dt.month
        df_plot["omzet"] = df_plot["jumlah_beli"] * df_plot["harga"]
        grouped = df_plot.groupby(["tahun", "bulan"])["omzet"].sum().unstack(level=0).fillna(0)

        for th in (tahun1, tahun2):
            if th not in grouped.columns:
                grouped[th] = 0

        months_idx = list(range(1, 13))
        grouped = grouped.reindex(months_idx, fill_value=0)

        month_labels = [self.nama_bulan_id[m] for m in months_idx]
        grouped["Nama Bulan"] = month_labels

        fig, ax = plt.subplots(figsize=(6, 3))

        warna_tahun = {
            tahun1: "#4A6CF7",
            tahun2: "#F78383"
        }

        tahun_list = [tahun1] if tahun1 == tahun2 else [tahun1, tahun2]
        for th in tahun_list:
            y = grouped.get(th, pd.Series(index=months_idx, data=0)).values
            x = grouped["Nama Bulan"].values

            ax.plot(x, y, marker="o", linewidth=1.8, label=f"Tahun {th}", color=warna_tahun[th])
            ax.fill_between(x, y, color=warna_tahun[th], alpha=0.25)

        ax.set_title(title)
        ax.tick_params(axis='y', which='both', left=False, labelleft=True)
        def format_rupiah(x, pos):
            if x >= 1_000_000:
                return f"Rp {x/1_000_000:.0f} jt"
            else:
                return f"Rp {x/1_000:.0f} rb"
        ax.yaxis.set_major_formatter(FuncFormatter(format_rupiah))
        ax.legend(loc="lower center", bbox_to_anchor=(0.5, -0.35), ncol=1 if tahun1 == tahun2 else 2, fontsize="x-small")
        fig.tight_layout()

        cursor = mplcursors.cursor(ax.lines, hover=True)
        cursor.connect("add", lambda sel: sel.annotation.set_text(
            f"{sel.artist.get_label()}\nBulan: {sel.artist.get_xdata()[sel.index]}\nOmzet: Rp{int(sel.target[1]):,}".replace(",", ".")))

        self.graph_canvas = FigureCanvas(fig)
        self.graph_container.layout().addWidget(self.graph_canvas)
        pivot_df = grouped.set_index("Nama Bulan")[[tahun1, tahun2]]
        self.update_graph_table(pivot_df, tahun1, tahun2)

    def update_graph_table(self, pivot_df, tahun1, tahun2):
        pivot_df = pivot_df.reindex(self.urutan_bulan).fillna(0).astype(int)

        self.graph_table.clear()
        self.graph_table.setRowCount(len(pivot_df))

        if tahun1 == tahun2:
            self.graph_table.setColumnCount(1)
            self.graph_table.setHorizontalHeaderLabels([f"Tahun {tahun1}"])

            for i, bulan in enumerate(pivot_df.index):
                omzet = pivot_df.iloc[i, 0]
                rupiah = f"Rp {omzet:,}".replace(",", ".")
                self.graph_table.setItem(i, 0, QTableWidgetItem(rupiah))
        else:
            self.graph_table.setColumnCount(2)
            self.graph_table.setHorizontalHeaderLabels([
                f"Tahun {tahun1}", f"Tahun {tahun2}"
            ])

            for i, bulan in enumerate(pivot_df.index):
                for j, tahun in enumerate([tahun1, tahun2]):
                    omzet = pivot_df.get(tahun, pd.Series(dtype=int)).get(bulan, 0)
                    rupiah = f"Rp {omzet:,}".replace(",", ".")
                    self.graph_table.setItem(i, j, QTableWidgetItem(rupiah))

        self.graph_table.setVerticalHeaderLabels(pivot_df.index.tolist())
        self.graph_table.verticalHeader().setVisible(True)

        header = self.graph_table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.ResizeToContents)
        header.setStretchLastSection(True)

    def update_top5_table(self, dataframe, tahun):
        df = dataframe.copy()
        df = df[df["tahun"] == tahun]
        df["harga"] = pd.to_numeric(df["harga"], errors="coerce").fillna(0)
        df["jumlah_beli"] = pd.to_numeric(df["jumlah_beli"], errors="coerce").fillna(0)
        df["omzet"] = df["harga"] * df["jumlah_beli"]
        df_grouped = df.groupby("nama_produk", dropna=True)["omzet"].sum().reset_index()
        df_grouped = df_grouped[~df_grouped["nama_produk"].str.lower().str.contains("total")]
        top5 = df_grouped.sort_values("omzet", ascending=False).head(5).reset_index(drop=True)
        top5["Omzet"] = top5["omzet"].apply(lambda x: f"Rp {int(x):,}".replace(",", "."))

        top5_display = pd.DataFrame({
            "Rank": [str(i + 1) for i in range(len(top5))],
            "Produk": top5["nama_produk"],
            f"Total {tahun}": top5["Omzet"]
        })

        self.top5_table.clear()
        self.top5_table.setRowCount(len(top5_display))
        self.top5_table.setColumnCount(3)
        self.top5_table.setHorizontalHeaderLabels(top5_display.columns.tolist())
        self.top5_table.verticalHeader().setVisible(False)

        for i in range(len(top5_display)):
            for j in range(3):
                self.top5_table.setItem(i, j, QTableWidgetItem(str(top5_display.iat[i, j])))

        header = self.top5_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.Fixed)
        self.top5_table.setColumnWidth(1, 160)
        header.setSectionResizeMode(2, QHeaderView.ResizeToContents)

    def export_summary(self):
        produk = self.produk_combo.currentText()
        if produk == "Semua Produk":
            produk = None

        bulan1 = self.bulan1_combo.currentData()
        bulan2 = self.bulan2_combo.currentData()
        tahun1 = self.tahun1_combo.currentData()
        tahun2 = self.tahun2_combo.currentData()

        summary_df, _ = generate_summary_table(
            self.dataframe,
            produk_filter=produk,
            bulan1=bulan1,
            bulan2=bulan2,
            tahun1=tahun1,
            tahun2=tahun2,
            return_filtered=True
        )

        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Export Tabel Summary",
            "",
            "Excel Files (*.xlsx);;CSV Files (*.csv)"
        )
        if not file_path:
            return
    
        if file_path.endswith(".csv"):
            summary_df.to_csv(file_path, index=False)
        else:
            if not file_path.endswith(".xlsx"):
                file_path += ".xlsx"
            summary_df.to_excel(file_path, index=False)

        QMessageBox.information(self, "Berhasil", "Summary berhasil diekspor!")