import pandas as pd

def generate_summary_table(df: pd.DataFrame, produk_filter=None, bulan1=None, bulan2=None, tahun1=None, tahun2=None, return_filtered=False):
    df = df.copy()

    if "tgl_pesan" not in df.columns:
        raise ValueError("Kolom 'tgl_pesan' tidak ditemukan pada raw data.")

    df["tgl_pesan"] = pd.to_datetime(df["tgl_pesan"], errors="coerce")
    df = df.dropna(subset=["tgl_pesan"])

    df["tahun"] = df["tgl_pesan"].dt.year
    df["bulan"] = df["tgl_pesan"].dt.month

    if produk_filter:
        df = df[df["nama_produk"] == produk_filter]

    filtered_produk_list = sorted(df["nama_produk"].dropna().unique().tolist())

    if bulan1 and not bulan2:
        bulan2 = bulan1
    if bulan2 and not bulan1:
        bulan1 = bulan2

    if tahun1 and not tahun2:
        tahun2 = tahun1 + 1
    if tahun2 and not tahun1:
        tahun1 = tahun2 - 1

    if not bulan1 or not bulan2 or not tahun1 or not tahun2:
        return (pd.DataFrame(), filtered_produk_list) if return_filtered else pd.DataFrame()

    col_jml_1 = f"Jumlah Terjual ({bulan1}/{tahun1})"
    col_pres_1 = f"Presentase ({bulan1}/{tahun1})"
    col_tot_1 = f"Total Pendapatan ({bulan1}/{tahun1})"

    col_jml_2 = f"Jumlah Terjual ({bulan2}/{tahun2})"
    col_pres_2 = f"Presentase ({bulan2}/{tahun2})"
    col_tot_2 = f"Total Pendapatan ({bulan2}/{tahun2})"

    col_selisih_pendapatan = f"Selisih Pendapatan ({bulan1}/{tahun1}) vs ({bulan2}/{tahun2})"
    col_selisih_presentase = f"Selisih Presentase ({bulan1}/{tahun1}) vs ({bulan2}/{tahun2})"

    summary = []
    grouped = df.groupby("nama_produk")

    presentase_list = []

    for idx, (produk, group) in enumerate(grouped, start=1):
        periode1 = group[(group["bulan"] == bulan1) & (group["tahun"] == tahun1)]
        jumlah_terjual_1 = periode1["jumlah_beli"].sum()
        total_pendapatan_1 = (periode1["jumlah_beli"] * periode1["harga"]).sum()

        total_all_bulan1 = df[(df["bulan"] == bulan1) & (df["tahun"] == tahun1)]["jumlah_beli"].sum()
        presentase_1 = (jumlah_terjual_1 / total_all_bulan1 * 100) if total_all_bulan1 else 0
        presentase_list.append((produk, presentase_1))

        periode2 = group[(group["bulan"] == bulan2) & (group["tahun"] == tahun2)]
        jumlah_terjual_2 = periode2["jumlah_beli"].sum()
        total_pendapatan_2 = (periode2["jumlah_beli"] * periode2["harga"]).sum()

        total_all_bulan2 = df[(df["bulan"] == bulan2) & (df["tahun"] == tahun2)]["jumlah_beli"].sum()
        presentase_2 = (jumlah_terjual_2 / total_all_bulan2 * 100) if total_all_bulan2 else 0

        selisih_pendapatan = total_pendapatan_1 - total_pendapatan_2
        selisih_presentase = presentase_1 - presentase_2

        summary.append({
            "No": idx,
            "Nama Produk": produk,
            col_jml_1: jumlah_terjual_1,
            col_pres_1: f"{presentase_1:.2f}%",
            col_tot_1: f"Rp {total_pendapatan_1:,.0f}".replace(",", "."),

            col_jml_2: jumlah_terjual_2,
            col_pres_2: f"{presentase_2:.2f}%",
            col_tot_2: f"Rp {total_pendapatan_2:,.0f}".replace(",", "."),

            "Keterangan": "",
            col_selisih_pendapatan: f"Rp {selisih_pendapatan:,.0f}".replace(",", "."),
            col_selisih_presentase: f"{selisih_presentase:.2f}%"
        })

    df_summary = pd.DataFrame(summary)

    if len(presentase_list) > 0:
        tertinggi = max(presentase_list, key=lambda x: x[1])[0]
        terendah = min(presentase_list, key=lambda x: x[1])[0]

        for i in df_summary.index:
            produk = df_summary.at[i, "Nama Produk"]

            if produk == tertinggi:
                df_summary.at[i, "Keterangan"] = "Terlaris"
            elif produk == terendah:
                df_summary.at[i, "Keterangan"] = "Perlu Promosi"
            else:
                selisih_pres = float(df_summary.at[i, col_selisih_presentase].replace("%", ""))

                if 5 <= abs(selisih_pres) <= 10:
                    df_summary.at[i, "Keterangan"] = "Stabil"
                elif abs(selisih_pres) > 10:
                    df_summary.at[i, "Keterangan"] = "Musiman"
                else:
                    df_summary.at[i, "Keterangan"] = "-"

    if not df_summary.empty:
        subtotal_jml_1 = df_summary[col_jml_1].sum()
        subtotal_tot_1 = df_summary[col_tot_1].str.replace("Rp ", "").str.replace(".", "").astype(int).sum()

        total_all = df[(df["bulan"] == bulan1) & (df["tahun"] == tahun1)]["jumlah_beli"].sum()
        subtotal_pres_1 = (subtotal_jml_1 / total_all * 100) if total_all else 0

        subtotal_jml_2 = df_summary[col_jml_2].sum()
        subtotal_tot_2 = df_summary[col_tot_2].str.replace("Rp ", "").str.replace(".", "").astype(int).sum()

        total_all2 = df[(df["bulan"] == bulan2) & (df["tahun"] == tahun2)]["jumlah_beli"].sum()
        subtotal_pres_2 = (subtotal_jml_2 / total_all2 * 100) if total_all2 else 0

        subtotal_selisih_pendapatan = df_summary[col_selisih_pendapatan].str.replace("Rp ", "").str.replace(".", "").astype(int).sum()
        subtotal_selisih_presentase = df_summary[col_selisih_presentase].str.replace("%", "").astype(float).sum()

        subtotal_row = {
            "No": "",
            "Nama Produk": "SUBTOTAL",

            col_jml_1: subtotal_jml_1,
            col_pres_1: f"{subtotal_pres_1:.2f}%",
            col_tot_1: f"Rp {subtotal_tot_1:,.0f}".replace(",", "."),

            col_jml_2: subtotal_jml_2,
            col_pres_2: f"{subtotal_pres_2:.2f}%",
            col_tot_2: f"Rp {subtotal_tot_2:,.0f}".replace(",", "."),

            "Keterangan": "",

            col_selisih_pendapatan: f"Rp {subtotal_selisih_pendapatan:,.0f}".replace(",", "."),
            col_selisih_presentase: f"{subtotal_selisih_presentase:.2f}%"
        }

        df_summary.loc[len(df_summary)] = subtotal_row

    return (df_summary, filtered_produk_list) if return_filtered else df_summary